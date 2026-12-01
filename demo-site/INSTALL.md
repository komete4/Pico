# Pico Lab · first manual installation

This experimental package belongs to the independent Pico revival in
komete4/Pico, branch `revival`. Original authorship and the MIT license are
preserved. It is not a stable release or an official succession. Use these
instructions for a new installation on hosting you control. The Spanish guide is
available in [INSTALAR.md](INSTALAR.md).

## Before uploading

1. Use `pico-website-0.1.0-beta.1.zip` for the bilingual editorial website
   and complete manual. The native minimum is `pico-revival-0.1.0-beta.1.zip`,
   with its own welcome pages. CI builds call these `pico-lab-manual.zip`
   and `pico-revival-candidate.zip`, respectively. The source ZIP downloaded with GitHub's Code button is not this
   installable package. Obtain prepared packages from
   [release assets, when available](https://github.com/komete4/Pico/releases),
   or the artifacts of an identified successful
   [manual build](https://github.com/komete4/Pico/actions/workflows/beta-preparation.yml).
2. Compare the ZIP's SHA-256 with its `SHA256SUMS`. In PowerShell:
   `Get-FileHash -Algorithm SHA256 -LiteralPath .\pico-website-0.1.0-beta.1.zip`.
   On Linux: `sha256sum -c SHA256SUMS` from the directory containing the files.
   If it does not match, do not continue with that copy. Keep the ZIP, list
   and manifests outside the public directory; the hash does not replace
   trust in their origin.
3. Confirm PHP 8.3, 8.4 or 8.5 with DOM and native mbstring, security patches,
   `display_errors=Off` and private logs. No database or Composer command on
   the hosting server is needed.

## Extract and configure

4. Extract into a new directory. The package contains:

   ```text
   LEEME.md
   lab-manifest.json
   candidate-build-manifest.json
   pico/
       index.php
       .htaccess
       config/config.yml
       content/index.md
       themes/default/
       themes/cabros/      # editorial package; ordinary manual uses lab/
       assets/manual/archivo.svg
       assets/manual/file.svg
       lib/
       vendor/
   ```

5. Publish only the contents of `pico/`, in a separate test site. Its document
   root must contain `index.php` directly. Retain hidden files, including
   `.htaccess`. Do not publish the directory holding the ZIP/manifests.
6. Edit `pico/config/config.yml` before uploading, or `config/config.yml` from
   inside the site: change `base_url: https://example.com/` to the real URL,
   with a final `/` and any installation prefix. Change `site_title` if desired.
   Retain the packaged theme (`cabros` for the editorial website, `lab` for
   the ordinary manual), `debug: false`, `autoescape: html` and disabled caching.
   The manual ZIP starts with `rewrite_url: false`: English pages use routes
   such as `?en/publish`; the English home is `/` and the Spanish home is `?es`.
   Keep `language: es` as the fallback for unmarked owner content; the shipped
   pages declare their own language. Do not enable clean addresses until you
   have verified the server rules.

## Protect and open

7. On Apache 2.4, retain the complete `.htaccess`: the tested profile requires
   AllowOverride All, mod_rewrite, mod_authz_core, mod_dir and PHP. The rules
   disable directory listing/MultiViews and deny sources and PHP other than
   index.php. If they do not apply, equivalent rules are needed before exposing
   the site. `rewrite_url: false` is not a substitute for this protection;
   without mod_rewrite, the package fails with 403.
8. Nginx ignores `.htaccess`: adapt its real profile, including denials, with
   whoever manages the hosting. The verified guidance and rules are in
   [DEPLOYMENT.md](https://github.com/komete4/Pico/blob/revival/docs/revival/DEPLOYMENT.md)
   and [nginx.conf](https://github.com/komete4/Pico/blob/revival/tests/deployment/nginx.conf).
   Do not use a rule that executes any PHP file. The tested profiles cover
   domain-root hosting; subdirectories, TLS and hosting panels require their
   own checks. `php -S` is only for local preview, never production.
9. Open the home page and `?en/install`. Visit pages, the image and stylesheet.
   Using the correct installation prefix, check that `/config/config.yml`,
   `/content/index.md`, `/vendor/autoload.php`, `/lib/Pico.php` and
   `/themes/cabros/index.twig` (or the selected theme) return 403/404 without displaying content. A home
   page returning 200 is not enough. Open an invented route and check HTTP 404.
   If protection fails, remove public exposure until it is corrected.

## Your exercise

10. Copy `content/index.md` outside the published directory; change a sentence
    on the home page, save/upload and reload.
11. Create `content/hello.md` as UTF-8 with this text:

    ```markdown
    ---
    Title: My first page
    Description: My first manual Pico experiment.
    Language: en
    ---

    # Hello from my directory.

    I am trying **Markdown** in my own installation.
    ```

12. Open `?hello` from your site's root. Change the title and sentence,
    save/upload and reload. Then add your own image to `assets/` and link to it
    by following the files-and-routes chapter.
13. Keep a copy of `hello.md` outside the public tree; remove it, check the 404
    response and restore it. Restore the original home page too if you wish.
14. Record what you did, where you hesitated, errors, assistance and previous
    technical experience. Measure time only if you actually observe it. A first
    technical session is not by itself an independent beginner trial. Record
    your session separately; a successful assisted installation does not by
    itself establish beginner acceptance.

## If you assemble the manual on top of the native ZIP

Use a new copy. From the repository, copy `demo-site/content/` to `content/`,
replacing the copy's welcome pages, `demo-site/themes/lab/` to `themes/lab/`,
and `demo-site/assets/` to `assets/`. Retain `themes/default/`: Lab uses its CSS.
Use `demo-site/config/config.yml` as a reference for editing your configuration;
set your URL and do not overwrite a real website's configuration.

The source config uses the project's demonstration address. The manual ZIP
changes only its copy to example.com and `rewrite_url: false`, recording the
change. Set your own URL and server-appropriate routing. The demonstration's
initial build origin is documented, but subsequent owner changes mean its live
files are not a substitute for this package's manifest or your own backup.

Do not replace `index.php`, `lib/`, `vendor/`, `.htaccess` or licenses when
adding content; never copy secrets or drafts into the public tree.

The complete manual opens from its own home page. The only ordered backlog is
[ROADMAP.md](https://github.com/komete4/Pico/blob/revival/ROADMAP.md).
