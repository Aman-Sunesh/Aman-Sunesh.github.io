# Aman Sunesh · Research Portfolio

This is the source for [Aman Sunesh’s research website](https://aman-sunesh.github.io/). It uses static HTML, CSS, and JavaScript and builds with Python 3.11 or newer and its standard library.

## Preview locally

Run these commands from the repository root and open `http://localhost:8000/`.

```sh
python build.py
python -m http.server 8000 --directory _site
```

The build regenerates `_site/` with the homepage, project pages, sitemap, and the public assets used by the site.

## Update the site

- Edit `research.json` for research descriptions, author lists, links, and results. The order of entries sets the homepage order. An entry with `details` gets a project page and a sitemap URL based on its `id`.
- Edit `news.json` for milestones. Use `YYYY-MM-DD` dates and link to the corresponding project by its `id`. The homepage shows the six most recent items and moves older items into the expandable archive.
- Edit `media.json` to select public media for each project. The first entry is the homepage preview. Later entries appear on the project detail page. Use WebP posters and H.264 MP4 videos with web-optimized encoding. Videos start muted. Describe simulations and accelerated playback in their captions. Keep the comparison gallery and unused media local.
- Replace `cv/Aman_Sunesh_CV.pdf` with the public CV. Keep original research files and unpublished material outside this repository.

## Deploy to GitHub Pages

In **Settings → Pages**, the publishing source is **GitHub Actions**. Push changes to `main` to run **Deploy to GitHub Pages** and publish `_site/`. In **Actions**, open the run to check its status and follow the deployment link. Check the affected pages at the public URL after the run completes.
