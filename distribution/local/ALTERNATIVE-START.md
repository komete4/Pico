# Pico Local — official-download review candidate

**Private candidate, not approved for publication.** This is a separate profile
from the self-contained internal ZIP. It contains Pico and the launcher, **not
PHP or Microsoft runtime binaries**. Do not copy its files over an existing kit.

## Before starting

Use Windows 11 x64, Windows PowerShell 5.1 and a folder you can edit. A compatible
Microsoft Visual C++ x64 runtime must already be installed. The conservative
tested minimum is `VCRUNTIME140.dll` version **14.44.35211.0** in Windows'
System32; it is not a claim about the oldest version PHP could support.

If the prerequisite is missing, obtain it directly from
[Microsoft's official Visual C++ downloads](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist?view=msvc-170).
Review its terms yourself. Its installer can require administrator approval.
Pico does not install it, accept its license or copy its DLLs. Ask your computer's
administrator if necessary. This profile does **not** promise operation on every
fresh Windows installation without setup or administrator help.

## Start Pico

1. Extract the whole candidate ZIP into a new writable folder.
2. With Internet access, double-click **Start Pico.cmd**. On the first use it
   obtains the fixed official PHP **8.4.28 NTS VS17 x64** archive from
   `downloads.php.net`, verifies SHA-256 and prepares its own runtime folder.
   No system installation or PATH change is performed. Keep the window open.
3. On later uses, double-click **Start Pico.cmd** again. The verified PHP files
   are reused; a new download is not required. **Get PHP.cmd** is an optional
   preparation/troubleshooting shortcut, not an extra required step.

The PHP archive checksum is
`c1f9280588b7b6ad7b518969022f0b0175f106fab9d0639ad0e4ce7cd47ac1ed`.
PHP comes directly from its vendor, not from a Pico mirror. If download or
verification fails, stop and read the error; never bypass certificate checks or
replace a checksum. The preparation step does not overwrite your web files.
If the download fails or is interrupted, close the error window and retry
**Start Pico.cmd** with Internet available. An interrupted download is never
executed. The next attempt cleans only its own marked partial download and
leaves `web` alone. Do not copy foreign DLLs or another runtime into this kit.

## Write and view

The browser opens when Pico responds at **http://127.0.0.1:8139/**. Edit
`web/content/index.md` with Notepad, save as UTF-8, and refresh. To add a page,
create `web/content/hello.md` containing:

```markdown
---
Title: Hello
---

# My first page

These are my words.
```

Open `http://127.0.0.1:8139/?hello`. For `web/content/notes/day.md`, use
`http://127.0.0.1:8139/?notes/day`. Direct paths also work with the supplied
preview router. In Notepad, select **All files** when saving a new file so it
does not become `hello.md.txt`.

Put pictures in `web/assets` and use
`![Describe the picture](%assets_url%/photo.jpg)`. Change `site_title` in
`web/config/config.yml` for your site's name. The initial theme is `default`;
compatible optional themes belong in `web/themes` and need their own tests.

Press **Enter** in the launcher window to stop. If port 8139 is occupied, the
launcher reports it and stops no other application. It listens only on this
computer and never rewrites Markdown or configuration. This development server
must not be exposed to the Internet.

After preparation, no runtime download is needed for normal starts. Back up or
move the whole `web` folder while Pico is stopped. For compatible PHP hosting,
copy `web`, set its public `base_url`, and follow `web/INSTALL.md` for protection.
Keep runtime/setup files outside the public web root. To try another local kit,
extract it separately and move a backup of your existing whole `web` folder;
never unzip starter content over your work.

The preparation flow has to be judged separately from the original portable
goal. See the candidate's evidence: a prepared development machine is not a
clean Windows test. Downloaded-ZIP/SmartScreen, Explorer extraction, a standard
user's Notepad/edit/restart workflow on a clean image and the missing-CRT
installation path remain acceptance checks until actually observed.
