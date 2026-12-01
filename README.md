# Portfolio · cisavalentino.digital

Source of my portfolio site, deployed automatically with GitHub Actions.

```
push to main ──► check job ──────────────► deploy job ─────────────────────► verify
                 tools/check.py             rsync over SSH                    checksum of every file
                 · local links exist        · dedicated user, no sudo         on the server must match
                 · every <img> has alt      · only /var/www/portfolio         the commit, or the run fails
                 · images under 600 KB
```

## How it works

- **Static site** in `site/`: one HTML page with a print stylesheet, so the same page is also exported as the PDF portfolio.
- **Checks** (`tools/check.py`, Python standard library only) run on every push and pull request. A broken link, missing image, or image without alt text fails the build and nothing is deployed. The script runs its own self-test first.
- **Deploy** runs only on `main` after the checks pass. It connects as `portfolio-deploy`, a Linux user created only for this job: it has no sudo, its SSH key is marked `restrict`, and it owns only `/var/www/portfolio`.
- **Verification** compares a checksum of every file in `site/` with the files on the server after upload.
- **Web server:** Caddy serves the folder with automatic HTTPS, gzip, and basic security headers. It runs next to other sites on the same server, and the portfolio block was added after `caddy validate` passed.

## Secrets used by the workflow

| Secret | Content |
|---|---|
| `DEPLOY_KEY` | Private SSH key for `portfolio-deploy` (used only by this workflow) |
| `DEPLOY_KNOWN_HOSTS` | Server host key, so the connection fails if the server is impersonated |
| `DEPLOY_TARGET` | `user@host` of the server |

## Local use

```bash
python3 tools/check.py site          # same checks as CI
# PDF: open site/portofolio.html in Chromium and print, or:
chrome --headless --no-pdf-header-footer --print-to-pdf=portfolio.pdf site/portofolio.html
```

Personal data on certificates (date of birth, home addresses) is masked before publishing.
