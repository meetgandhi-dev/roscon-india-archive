document.addEventListener("DOMContentLoaded", () => {
    const DATA_URL = "_static/data/roscon_india_videos.json";
    const categories = {
        talks: "Talks",
        keynotes: "Keynotes",
        panel_discussions: "Panel Discussions"
    };

    let archiveData = null;
    let selectedYear = null;
    let selectedCategory = "all";
    let searchQuery = "";

    const app = document.getElementById("archive-app");

    async function loadArchive() {
        try {
            const response = await fetch(DATA_URL);

            if (!response.ok) {
                throw new Error(`Unable to load archive JSON: ${response.status}`);
            }

            archiveData = await response.json();

            const years = Object.keys(archiveData.years || {})
                .sort((a, b) => Number(b) - Number(a));

            if (!years.length) {
                throw new Error("No conference years found in the archive.");
            }

            selectedYear = years[0];
            render();

        } catch (error) {
            console.error(error);
            app.innerHTML = `
                <div class="archive-error">
                    <h2>Unable to load the video archive</h2>
                    <p>Please check that the JSON file exists in
                    <code>_static/data/roscon_india_videos.json</code>.</p>
                </div>
            `;
        }
    }

    function getVideos() {
        const yearData = archiveData.years[selectedYear] || {};
        let videos = [];

        const categoryKeys = selectedCategory === "all"
            ? Object.keys(categories)
            : [selectedCategory];

        categoryKeys.forEach(category => {
            const categoryVideos = yearData[category] || [];

            categoryVideos.forEach(video => {
                // Display only records with a video ID that are
                // not explicitly marked private, deleted or unknown.
                if (
                    video.video_id &&
                    !["private", "deleted", "unknown"].includes(
                        video.availability
                    )
                ) {
                    videos.push({
                        ...video,
                        category
                    });
                }
            });
        });

        if (searchQuery) {
            const query = searchQuery.toLowerCase();

            videos = videos.filter(video =>
                (video.title || "").toLowerCase().includes(query)
            );
        }

        return videos;
    }

    function getCategoryCount(year, category) {
        const videos = archiveData.years[year]?.[category] || [];

        return videos.filter(video =>
            video.video_id &&
            !["private", "deleted", "unknown"].includes(
                video.availability
            )
        ).length;
    }

    function getTotalCount(year) {
        return Object.keys(categories).reduce(
            (total, category) =>
                total + getCategoryCount(year, category),
            0
        );
    }

    function render() {
        const years = Object.keys(archiveData.years || {})
            .sort((a, b) => Number(b) - Number(a));

        const videos = getVideos();

        app.innerHTML = `
            <section class="archive-hero">
                <div class="hero-label">THE ROSCON INDIA COLLECTION</div>
                <h1>Explore. Learn. Build.</h1>
                <p>
                    Discover recorded talks, keynotes and panel discussions
                    from ROSCon India.
                </p>
                <div class="hero-total">
                    <strong>${years.reduce(
                        (sum, year) => sum + getTotalCount(year), 0
                    )}</strong>
                    <span>available videos in the archive</span>
                </div>
            </section>

            <section class="archive-content">

                <div class="year-section">
                    <div class="section-heading">
                        <div>
                            <span class="section-eyebrow">CONFERENCE ARCHIVE</span>
                            <h2>Browse by year</h2>
                        </div>
                    </div>

                    <div class="year-tabs">
                        ${years.map(year => `
                            <button
                                class="year-tab ${year === selectedYear ? "active" : ""}"
                                data-year="${year}">
                                <span>${year}</span>
                                <small>${getTotalCount(year)} videos</small>
                            </button>
                        `).join("")}
                    </div>
                </div>

                <div class="filter-section">
                    <div class="section-heading">
                        <div>
                            <span class="section-eyebrow">${selectedYear} COLLECTION</span>
                            <h2>Browse sessions</h2>
                        </div>
                    </div>

                    <div class="archive-toolbar">
                        <div class="category-tabs">
                            <button class="category-tab ${selectedCategory === "all" ? "active" : ""}"
                                data-category="all">All sessions</button>

                            ${Object.entries(categories).map(([key, label]) => `
                                <button
                                    class="category-tab ${selectedCategory === key ? "active" : ""}"
                                    data-category="${key}">
                                    ${label} (${getCategoryCount(selectedYear, key)})
                                </button>
                            `).join("")}
                        </div>

                        <input
                            type="search"
                            id="video-search"
                            class="video-search"
                            placeholder="Search videos..."
                            value="${escapeHTML(searchQuery)}"
                            aria-label="Search videos by title">
                    </div>

                    <div class="results-heading">
                        <span>${videos.length} video${videos.length === 1 ? "" : "s"} found</span>
                    </div>

                    <div class="video-grid">
                        ${videos.length
                            ? videos.map(createVideoCard).join("")
                            : `
                                <div class="empty-state">
                                    <h3>No videos found</h3>
                                    <p>Try another category or search term.</p>
                                </div>
                            `
                        }
                    </div>
                </div>
            </section>

            <footer class="archive-footer">
                <p>ROSCon India Video Archive</p>
                <span>
                    Video content belongs to its respective creators and
                    is hosted on YouTube.
                </span>
            </footer>
        `;

        attachEventListeners();
    }

    function createVideoCard(video) {
        const thumbnail = video.thumbnail ||
            `https://img.youtube.com/vi/${encodeURIComponent(video.video_id)}/hqdefault.jpg`;

        const title = escapeHTML(video.title || "Untitled video");
        const category = categories[video.category];

        return `
            <a class="video-card"
               href="https://www.youtube.com/watch?v=${encodeURIComponent(video.video_id)}"
               target="_blank"
               rel="noopener noreferrer">

                <div class="video-thumbnail">
                    <img
                        src="${escapeHTML(thumbnail)}"
                        alt="${title}"
                        loading="lazy">

                    <span class="play-button" aria-label="Play on YouTube">
                        ▶
                    </span>
                </div>

                <div class="video-info">
                    <span class="video-category">${category}</span>
                    <h3>${title}</h3>
                    <span class="watch-link">Watch on YouTube ↗</span>
                </div>
            </a>
        `;
    }

    function attachEventListeners() {
        document.querySelectorAll("[data-year]").forEach(button => {
            button.addEventListener("click", () => {
                selectedYear = button.dataset.year;
                selectedCategory = "all";
                searchQuery = "";
                render();
            });
        });

        document.querySelectorAll("[data-category]").forEach(button => {
            button.addEventListener("click", () => {
                selectedCategory = button.dataset.category;
                render();
            });
        });

        const searchInput = document.getElementById("video-search");

        searchInput.addEventListener("input", event => {
            searchQuery = event.target.value;
            const cursorPosition = event.target.selectionStart;
            render();

            const updatedInput = document.getElementById("video-search");
            updatedInput.focus();
            updatedInput.setSelectionRange(cursorPosition, cursorPosition);
        });
    }

    function escapeHTML(value) {
        return String(value).replace(/[&<>"']/g, character => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        })[character]);
    }

    loadArchive();
});
