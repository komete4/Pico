# Beginner installation/publication observation

Status: **prepared, not performed by a human**. An automated rehearsal can verify
the kit but must never fill the participant's result fields or stand in for this
session. This is R16 evidence only after an actual participant completes it.

## Scope and setup

Use one volunteer without PHP/Composer/Git knowledge and synthetic content only.
Ask permission to observe; recording is not required. Use an anonymous code such
as P01, not a name/contact detail. Record reading language and comfort with the
English starter welcome, since this can confound the Spanish task sheet.

The preconfigured PHP host, browser, text editor and archive download are setup,
outside the first-publication timer. The task includes extracting the prepared
archive, setting one public URL, editing a Markdown page, creating another page
and restoring a content backup. Do not promise a five-minute result in advance.

Prepare a fresh kit from the exact clean candidate and its SHA256:

```sh
python scripts/prepare-user-test.py --archive dist/pico-revival-candidate.zip --output artifacts/user-test-kit --php /absolute/path/to/php --port 8082
```

On WIN11-WORK use the existing `.tools/php84/php.exe`. Start the generated
`INICIAR-PRUEBA.cmd` yourself before the participant arrives, or run the shown
PHP command on another supported host. It binds loopback only. The participant
does not need to operate a terminal. Keep the real demo on port 8080 separate.
Before installation, HTTP 503 with a short preparation message is expected.

Give the participant only `INICIO.txt`, `Pico.zip`, `EJEMPLO.txt`, the destination
folder and the URL. Do not pre-extract the package or change `base_url` for them.
Show the working folder once; do not explain the product steps. Ensure file
extensions/editor behavior match the intended real-user environment; record
those conditions instead of silently changing Windows preferences.

## Observe

Start the timer when the participant starts task 1. Record timestamps for:

1. Welcome page visible after installation/address setup.
2. First saved edit visible in the browser.
3. New Markdown page visible and opened via navigation.
4. Original home restored from the external backup.

The R16 target is first new-page publication in under five minutes on this
prepared host, **without procedural help**. Record the actual time even if it
misses that target. Also record failed attempts, misplaced files, save encoding,
`.md.txt` errors and every hint. Do not merge setup/download time into a marketing
claim or omit help from the result. If blocked, first ask what they expect to
happen; after a reasonable pause, offer help and record the exact intervention.

Afterward ask: what is a page, how would you publish another, how would you
restore a change, and where would a private draft go? Do not coach the answers.

## Result and acceptance

`RESULTADO.json` is blank until a human session. Fill durations/observations and
set `human_session_completed` only after the session. Keep any notes anonymous;
do not upload private files, recordings or identifiers to the repository.

Minimum usable beta evidence: a participant can install, publish, navigate and
restore without an unresolved blocker, with all assistance recorded. Review any
missed target or confusing step before deciding the beta gate. One session is
initial evidence, not proof for every user or accessibility need. Screen-reader
and text-resize user testing require their own observations.

The generated kit has no database, write endpoint, cloud account or AI service.
An automated rehearsal tests HTTP 503 before extraction, installation, URL
configuration, edit, real example publication and restore. Its report is labelled
`automated_rehearsal` and leaves the human result blank.
