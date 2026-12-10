# ROSCon India Video Archive

A static archive of recorded talks, keynotes, and panel discussions from ROSCon India, organized by conference year.

**Live website:** https://meetgandhi-dev.github.io/roscon-india-archive/

## Features

- Browse videos by conference year.
- Filter videos by Talks, Keynotes, and Panel Discussions.
- Search videos by title.
- Open videos directly on YouTube.
- Responsive interface for desktop and mobile.
- Automatically deploy the website through GitHub Pages when changes are pushed to the `main` branch.

## Project Structure

```text
roscon-india-archive/
├── .github/
│   └── workflows/
│       └── deploy.yml
├── docs/
│   ├── _static/
│   │   ├── css/
│   │   │   └── custom.css
│   │   ├── data/
│   │   │   └── roscon_india_videos.json
│   │   └── js/
│   │       └── archive.js
│   ├── conf.py
│   ├── index.rst
│   └── Makefile
├── extract_roscon_videos.py
├── roscon_india_videos.json
├── requirements.txt
└── README.md
```

## Prerequisites

- Python 3
- Git
- Google Cloud project
- YouTube Data API v3 enabled
- YouTube Data API key

## Initial Setup

Clone the repository:

```bash
git clone https://github.com/meetgandhi-dev/roscon-india-archive.git

cd roscon-india-archive
```

Create and activate a virtual environment:

```bash
python3 -m venv venv

source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## YouTube API Configuration

The extraction script uses YouTube Data API v3 to discover dedicated ROSCon India playlists and retrieve their video entries.

Configure your API key as an environment variable:

```bash
export YOUTUBE_API_KEY="YOUR_YOUTUBE_API_KEY"
```

Do not hardcode the API key in the Python script or commit it to the repository.

## Manually Refresh Video Data

The video archive is updated manually whenever new conference videos become available or existing playlist information needs refreshing.

### Step 1: Run the extraction script

From the repository root:

```bash
python3 extract_roscon_videos.py
```

This generates:

```text
roscon_india_videos.json
```

The script discovers dedicated playlists for:

- Talks
- Keynotes
- Panel Discussions

It supports the conference years configured in the extraction script.

General event playlists are ignored.

### Step 2: Update the website data

Copy the generated JSON into the Sphinx static data directory:

```bash
cp roscon_india_videos.json docs/_static/data/
```

Both JSON files should contain the same data.

### Step 3: Review the changes

Check which files have changed:

```bash
git status

git diff --stat
```

Review the JSON changes if required:

```bash
git diff -- roscon_india_videos.json
```

If there are no meaningful video data changes, there is no need to commit or deploy.

### Step 4: Build and validate locally

Build the Sphinx website:

```bash
cd docs

make clean
make html
```

Run a local HTTP server:

```bash
cd _build/html

python3 -m http.server 8000
```

Open:

http://localhost:8000

Verify the year navigation, category filters, search, thumbnails, and YouTube links.

Stop the server with `Ctrl+C` when finished.

### Step 5: Commit and push

Return to the repository root:

```bash
cd ~/test/roscon-india-archive
```

Stage the updated JSON files:

```bash
git add roscon_india_videos.json
git add docs/_static/data/roscon_india_videos.json
```

Commit:

```bash
git commit -m "Update ROSCon India video archive"
```

Push:

```bash
git push origin main
```

## Automatic Website Deployment

GitHub Actions is configured to build and deploy the website whenever a commit is pushed to the `main` branch.

The deployment workflow:

1. Checks out the latest repository.
2. Sets up Python.
3. Installs project dependencies.
4. Builds the Sphinx HTML website.
5. Publishes the generated website to GitHub Pages.

No manual deployment command is required.

**GitHub Actions:**  
https://github.com/meetgandhi-dev/roscon-india-archive/actions

**Live website:**  
https://meetgandhi-dev.github.io/roscon-india-archive/

## Maintenance

Video data is refreshed manually. There are no scheduled YouTube API calls or automatic playlist extraction jobs.

The website is rebuilt and deployed automatically whenever updated content or website changes are pushed to the `main` branch.

## Technology Stack

| Component | Technology |
|---|---|
| Video metadata extraction | Python |
| Video source | YouTube Data API v3 |
| Data storage | JSON |
| Static site generator | Sphinx |
| Frontend | HTML, CSS, JavaScript |
| Version control | Git |
| CI/CD | GitHub Actions |
| Hosting | GitHub Pages |
