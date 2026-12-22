# Publish Around the World in Several Variables on GitHub Pages

The repository contains the finished website in `dist/`: pages, local math assets, figures, CSV data, and all 18 PDFs. No server, database, npm install, or LaTeX is needed on GitHub.

1. Create a new public repository, for example `math22-applications`.
2. Push this folder as the repository root (keep `.github/workflows/deploy-pages.yml`, `dist/`, and `tests/` together).
3. In the repository, select **Settings → Pages → Build and deployment → Source → GitHub Actions**.
4. Push to `main`. If the push happened before Pages was enabled, run **Actions → Deploy Around the World in Several Variables to GitHub Pages → Run workflow**.
5. The site appears at `https://YOUR-USERNAME.github.io/math22-applications/`.

```sh
git remote add origin https://github.com/YOUR-USERNAME/math22-applications.git
git push -u origin main
```

All links are relative, so the site works under any project subpath. The deploy workflow runs `tests/validate_site.py` and `tests/checker.test.cjs` first. On a pull request, `.github/workflows/check.yml` also recomputes the printed arithmetic and opens every page in Chrome and checks math, layout, and accessibility. Work on a branch and open a pull request; merging it to `main` is what puts a change on the live site.

Simpler alternative: put only the contents of `dist/` at the root of a repository and choose **Deploy from a branch** (`main`, `/(root)`). Keep `.nojekyll`.

The worksheet PDFs link to `https://jha-abhinav.github.io/math22-applications/`. If you publish under a different account or repository name, change `REPO` in `source/content/course.py` (and the account name in `source/build_pdfs.py`) and rebuild the PDFs.
