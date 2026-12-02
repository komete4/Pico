// Internal, time-boxed compatibility probe. MIT. No Pico files are changed.
import { PHP } from '@php-wasm/universal';
import { loadNodeRuntime, createNodeFsMountHandler } from '@php-wasm/node';
import { resolve } from 'node:path';
import { performance } from 'node:perf_hooks';

const began = performance.now();
const php = new PHP(await loadNodeRuntime('8.4', { emscriptenOptions: { processId: process.pid } }));
try {
  if (process.argv[2]) await php.mount('/site', createNodeFsMountHandler(resolve(process.argv[2])));
  const response = await php.run({code: `<?php
    echo json_encode([
      'php_version' => PHP_VERSION, 'php_sapi' => PHP_SAPI,
      'integer_bytes' => PHP_INT_SIZE, 'os_family' => PHP_OS_FAMILY,
      'extensions' => get_loaded_extensions(),
      'dom' => class_exists('DOMDocument'),
      'mbstring' => function_exists('mb_strlen'),
      'mb_check_encoding' => function_exists('mb_check_encoding'),
      'mounted_content' => is_file('/site/content/index.md'),
      'mounted_index_sha256' => is_file('/site/content/index.md') ? hash_file('sha256','/site/content/index.md') : null
    ], JSON_PRETTY_PRINT|JSON_UNESCAPED_SLASHES);
  `});
  console.log(JSON.stringify({runtime_load_and_probe_ms: +(performance.now()-began).toFixed(3),
    result: response.json, exit_code: response.exitCode, errors: response.errors}, null, 2));
  if (!response.json.dom || !response.json.mbstring || !response.json.mb_check_encoding) process.exitCode = 2;
} finally { php.exit(); }
