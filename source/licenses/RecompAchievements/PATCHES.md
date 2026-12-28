# RecompAchievements source and patch inventory

## RecompAchievements SDK

Pinned upstream: [`e4646fba61fe46442ccbc87c1690a74dd9b73de5`](https://github.com/elripalda/RecompAchievements/commit/e4646fba61fe46442ccbc87c1690a74dd9b73de5).

The vendored tree contains 98 of the 118 upstream files. Every included file has the same Git blob SHA as the pinned upstream commit; no SDK source file is patched. The 20 omitted files are upstream build metadata, documentation, examples, sample programs and SDK tests. The exact omitted paths are recorded in [`SOURCE.txt`](SOURCE.txt).

## rcheevos

Pinned upstream: [`eea6461f172d37d36b0d56568f13a505e0a9fd86`](https://github.com/RetroAchievements/rcheevos/commit/eea6461f172d37d36b0d56568f13a505e0a9fd86).

The vendored subset contains 83 upstream files, each matching the pinned commit by Git blob SHA. It omits unused test and build files plus the client, API and hashing integrations. The local `VERSION` file records the upstream SHA and date; it is not an upstream source patch.

## cJSON

Pinned upstream: cJSON 1.7.19, [`c859b25da02955fef659d658b8f324b5cde87be3`](https://github.com/DaveGamble/cJSON/commit/c859b25da02955fef659d658b8f324b5cde87be3).

`cJSON.h` and the vendored MIT notice match upstream. `cJSON.c` adds only these three defensive checks:

1. `cJSON_SetNumberHelper` returns `NAN` for a null object instead of dereferencing it.
2. `print_array` rejects output nesting at `CJSON_NESTING_LIMIT`.
3. `print_object` rejects output nesting at `CJSON_NESTING_LIMIT`.

Patch relative to the pinned upstream `cJSON.c`:

```diff
--- a/sdk/third_party/cjson/cJSON.c
+++ b/sdk/third_party/cjson/cJSON.c
@@
 CJSON_PUBLIC(double) cJSON_SetNumberHelper(cJSON *object, double number)
 {
+    if (object == NULL)
+    {
+        return (double)NAN;
+    }
+
     if (number >= INT_MAX)
@@
     if (output_buffer == NULL)
     {
         return false;
     }
+
+    if (output_buffer->depth >= CJSON_NESTING_LIMIT)
+    {
+        return false; /* nesting is too deep */
+    }
 
     /* Compose the output array. */
@@
     if (output_buffer == NULL)
     {
         return false;
     }
+
+    if (output_buffer->depth >= CJSON_NESTING_LIMIT)
+    {
+        return false; /* nesting is too deep */
+    }
 
     /* Compose the output: */
```

These are local null-handling and recursion-limit checks. No other cJSON source edits were found in the pinned-tree comparison.

## License placement and use

The RecompAchievements license and both MIT dependency notices are retained in `source/licenses/RecompAchievements/`. The ROM-free installer staging script copies the notices into its `licenses/` directory. CMake links the SDK into the Frogger game runtime. The separate C# launcher does not use this SDK; it performs setup and starts the game. The SDK's RetroAchievements integration option remains off. The RecompAchievements license permits distribution with a Game and separately requires written permission for use in or for a Launcher.

The upstream RecompAchievements SDK tests and vendored rcheevos tests are not included in this repository and were not run here. The full Frogger runtime build compiled and linked the included SDK code.
