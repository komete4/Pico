# Pico Local — internal review prototype

Windows 11 x64 target. This complete copy is for internal evaluation. **Do not redistribute the
ZIP:** Microsoft runtime redistribution rights and LGPL rebuild/relink
requirements are not yet cleared. See `licenses/RUNTIME.md` and `licenses/`.

This candidate includes PHP and the pinned app-local `vcruntime140.dll` to test
first use without a download. Windows' UCRT remains an operating-system
dependency. First startup on clean Windows with Internet disconnected is
**pending**; successful use on the prepared development computer is separate.

1. Extract the entire ZIP into a folder you can edit. Do not run it inside the ZIP.
2. Double-click **Start Pico.cmd**. Keep its window open.
3. The browser opens when Pico is ready at **http://127.0.0.1:8139/**.
4. Open `web/content/index.md` in Notepad or another plain-text editor. Change
   a sentence, save as UTF-8, and refresh the browser.
5. To stop, return to the launcher window and press **Enter**. Ctrl+C or closing
   that window also stops this instance. Your files stay in `web`.

The launcher performs no PHP/CRT/Composer/Git/Docker system installation and
requests no elevation. It uses Windows PowerShell 5.1 and Windows' built-in .NET support. The server
listens only on this computer. It is a development server, not public hosting.

If port 8139 is occupied, the launcher reports an error and does not stop the
other application. Close that application yourself, then try again. A missing
or quarantined runtime file requires a fresh complete extraction; do not disable
antivirus or machine security policies. Startup errors identify a log under
`runtime/state`. Organisation policies can prevent running scripts; that setup
has not been validated.

If PHP still reports a missing Microsoft runtime on a clean machine, keep the
exact error/log. Do not download individual DLLs from other sites. The system
prerequisite fallback is Microsoft's official Visual C++ x64 redistributable:
review its terms and run its installer, which can require administrator help.
That fallback would be an additional manual step, not an accepted zero-setup
result. The tested app-local DLL version is 14.44.35211.0.

## Add a page or picture

Save `web/content/hello.md` as a plain-text file, with this content:

```markdown
---
Title: Hello
---

# My first page

These are my words.
```

Open **http://127.0.0.1:8139/?hello**. `http://127.0.0.1:8139/hello` also works
with this kit's router. A nested file `web/content/notes/day.md` uses
`http://127.0.0.1:8139/?notes/day`. Make sure the filename ends in `.md`, not
`.md.txt`; in Notepad's Save As dialog select **All files** and UTF-8.

Put a picture in `web/assets/photo.jpg` and write
`![Describe the picture](%assets_url%/photo.jpg)` in your Markdown.

Change your site's name in `web/config/config.yml` (`site_title`). The native
theme is selected by `theme: default`; compatible optional themes belong in
`web/themes` and need their own tests. The kit includes no theme downloader.

## Carry, back up or publish your website

Stop Pico before moving or backing up the folder. **`web` is your website.**
It includes content, assets, configuration, theme, engine and its seven libraries.
Keep the whole `web` folder together. `runtime`, `licenses` and `sources` belong
to the local review kit and are not the public web root.

To move to a compatible PHP hosting service, copy `web` to its protected site
directory and set `config/config.yml`'s `base_url` to the new public HTTPS URL,
ending in `/`. Follow `web/INSTALL.md` for server protection and PHP requirements.
Never expose PHP's development server to the Internet.

When trying another local runtime, extract it separately and copy your **whole
existing `web` folder** into that new kit while both are stopped. Back up first;
do not extract starter files on top of your work. The launcher never resets
your Markdown or configuration.

The current-host tests are described in the PR for issue #21. A clean Windows
x64 installation, downloaded-ZIP/SmartScreen behaviour and an independent
beginner session remain unverified. Functional tests do not clear redistribution.
