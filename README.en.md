# Fashion Portrait Series

[简体中文](README.md) · **English**

> **Codex Skill · V4.7**　|　13 A presets + 7 B shots　·　10 color looks　·　4 review passes

Create a portrait series with one consistent person or plan a garment-focused set for a shopping post. Portrait is the default. Choose commerce for apparel.

| A01 · Across the table | A04 · Full length | A07 · By the wall |
| :---: | :---: | :---: |
| ![Chin resting on hands](assets/guides/A01.png) | ![Leaning on a counter](assets/guides/v32/A04.png) | ![Turning by a wall](assets/guides/v32/A07.png) |

*These diagrams show framing and posture. The public package contains no original portrait photos.*

[Modes](#two-shooting-modes) · [Install](#install) · [First shoot](#first-shoot) · [Shot library](#shot-library) · [Color grading](#color-grading) · [Review and repairs](#review-and-repairs) · [Scripts and troubleshooting](#scripts-and-troubleshooting) · [Photography learning](#photography-learning) · [Cinematic photography](#cinematic-photography)

## Two shooting modes

| | Portrait · portrait (default) | Apparel · commerce |
| --- | --- | --- |
| Use | Personal portraits, recurring characters, travel outfits | Product styling, on-model views and shopping posts |
| Input | Character sheet or face, optional outfit | Front product photo, optional model, side, back and detail views |
| Full set | Seven separate 9:16 images, F02 candid phone style | Seven separate 3:4 images, F03 garment first |
| Test pair | Face and hands, then full length | B02 front and B06 detail |
| Review | Likeness, movement, mood and location continuity | Color, length, cut, construction and source evidence |

Portrait is the default. Clothing references or a mention of Xiaohongshu alone do not change modes. Ask for apparel marketing, product presentation or a B shot to switch. Override the count and aspect ratio as needed. A color proof still defaults to three versions of a single source frame.

~~~text
$fashion-portrait-series
Use commerce mode. Image 1 shows the front, 2 the back, 3 the cuff and 4 the model.
Make seven 3:4 images for a shopping post. Keep the original color and garment length.
Keep accessories clear of the product. Replace the missing side view with a front
variation and tell me which frame changed.
~~~

| ID | Product shot | Check |
| --- | --- | --- |
| B01 | Cover | Clear silhouette and full product |
| B02 | Full front | Shoulders, waist and length |
| B03 | Side | Seams, drape and slits |
| B04 | Back | Neckline, panels and closures |
| B05 | Styling crop | Collar, sleeves or waistband |
| B06 | Detail | Verified texture, hardware and stitching |
| B07 | Lifestyle | Garment movement during a short step |

With only a product photo, the skill can create an original adult model. Missing evidence for B03, B04 or B06 triggers a labeled front variation in a default set. Explicitly requested views with missing references pause with a `requires_reference` flag until the source is supplied. Plan and review each SKU separately when reusing a model. Check AI styling previews against the real item before publishing. Do not infer fiber content or fit measurements from an image.

**Retouching and review** — R01 documentary, R02 natural (default), R03 polished portrait and R04 commercial. Retouching is independent of C looks and L intensity. Reviews compare a full-length anchor, scene scale, body structure beneath clothes and gait. Only failed frames are retried, up to two proactive repair rounds. Scripts check annotations and manifests. Visual inspection is still required.

~~~sh
python scripts/angles.py plan --model ../person.png --retouch R02
python scripts/angles.py plan --purpose commerce --outfit ../front.jpg --side ../side.jpg --back ../back.jpg --detail ../detail.jpg --ids B01-B07
~~~

Use `--purpose` for the shoot type and `--mode` for the composition reference method. Override framing with `--aspect 4:5`. These commands only print plans. See [mode and review rules in Chinese](references/modes45.md). The free shot list and A examples below describe portrait mode.

## Cinematic photography

**Automatic by default.** The skill chooses one look and intensity for the series based on available light, materials and intended use. Portraits typically use M-L1 or M-L2. Commerce defaults to off or subtle to protect product color, texture and cut. Follow-up shots inherit the selection.

| Code | Look | Photographic treatment |
| --- | --- | --- |
| M01 | Natural | Quiet distracting highlights while keeping the street recognizable |
| M02 | Japanese | Use diffuse light to separate skin from pale fabrics |
| M03 | Hong Kong | Draw local color contrast from existing street and window lights |
| M04 | European arthouse | Frame the scene with architectural side light and negative space |
| M05 | Dramatic | Concentrate highlights while keeping dark fabric readable |
| M06 | Romantic | Soften backlight while retaining hair and eye detail |

**Intensity** — M-L0 off · M-L1 subtle · M-L2 natural · M-L3 pronounced · M-L4 strong. M controls light, depth and lens rendering. C controls grading and R controls retouching. Try M04-L2 with C04-L1 and R02. Switching M off leaves C grading available.

| Ask Codex | Expected output |
| --- | --- |
| Shoot a series using automatic cinematic styling | The current mode’s set with a brief rationale |
| Take a regular test pair with M04 at M-L2 | Two shots with one treatment |
| Compare cinematic looks on this photo | Three looks at a fixed intensity on one master |
| Compare M05-L1, M05-L2 and M05-L3 on one master | One look at three successive strengths |

**Single-master proofs** use your photo or one approved neutral frame. Every edit starts from the original, holding identity, pose, clothes, framing and base grade constant. Review each version for possible structural drift from generative editing. By default Codex delivers the ordered proofs with a recommendation and waits for your selection. Color-only proofs run separately.

### CLI examples

Run from the skill root and replace sample filenames. Commands produce JSONL plans only. Rendering requires an image tool. The master digest identifies the input file and cannot guarantee pixel alignment in edited outputs. See the [cinematic workflow](references/cinema47.md).

```sh
python -X utf8 scripts/angles.py plan --model face.png --cinema M04 --cinema-level M-L2 --grade C04-L1
python -X utf8 scripts/cinema47.py master.png --proof M01 M04 M06 --cinema-level M-L2
python -X utf8 scripts/cinema47.py master.png --proof M05-L1 M05-L2 M05-L3
```

## Photography learning

Build a notebook for each project. Supply a photograph on its own or include the original prompt, a failed frame and a revision.

| Try asking | What happens |
| --- | --- |
| Study these references for framing and daylight. Save locally. | Record observations, recurring patterns, exceptions and a next step. |
| Compare this prompt with the result. Analyze only, do not save. | Check what appeared, what conflicted and what remains uncertain. |
| Remember this preference for portraits only. | Apply it to portraits in this project and exclude it from commerce. |
| Review local failures and propose the next test. | Group findings by purpose and design a single-variable comparison. |

**Future shoots** keep cases, prompts, failures, styles and preferences separate. Only explicitly confirmed preferences and techniques tested through comparison inform planning for the matching mode. Current instructions and product evidence take priority. Ask to skip the notebook for one shoot or retire a preference while retaining history. Learning does not change model weights.

**Privacy** — Choose a private project outside Git and cloud sync folders. Its `.fashion-learning/` folder holds copies in `materials/` and entries in `records/`. Files are unencrypted. The helper runs locally without network access. Ordinary shoots do not automatically collect references. Only general guidance, tooling and synthetic tests belong in the public repository. Image analysis and generation depend on your model service.

Run these commands from the skill directory with the absolute path of your private project in place of PROJECT. See the [workflow and CLI examples](references/learning46.md).

```sh
python -X utf8 scripts/learn.py summary --project "PROJECT"
python -X utf8 scripts/learn.py context --project "PROJECT" --scope portrait
```

## Install

Use Codex with access to reference images and image generation and editing tools. Python 3.10+ and Pillow are recommended for the helper scripts. The repository includes no image model. The skill instructions and some command output are in Chinese. You can use the English prompts below.

**Fresh install** — Run these commands in PowerShell or a macOS or Linux shell. If the folder already exists, preserve your local version and any custom shot references first.

~~~sh
git clone https://github.com/YY4REALMAN/fashion-portrait-series.git "$HOME/.codex/skills/fashion-portrait-series"
cd "$HOME/.codex/skills/fashion-portrait-series"
python -m pip install Pillow
python scripts/angles.py check
~~~

Alternatively, select **Code → Download ZIP**. Extract the folder containing [SKILL.md](SKILL.md), rename it to `fashion-portrait-series` and place it under `~/.codex/skills/`. Adjust the path if you use a custom Codex home. Restart Codex and type `$fashion-portrait-series`. Substitute `python3` or `py` for `python` if needed.

## First shoot

Attach the references and describe what to take from each one. The order is flexible.

~~~text
$fashion-portrait-series
Use image 1 for the face, hair, skin tone and build. Use image 2 for the whole outfit
and image 3 only for the manicure. Near a used bookstore in autumn, casual phone photos
taken by a friend. Preserve the original build and keep accessories consistent.
Start with two test shots. Check the face, hands and shoe proportions.
~~~

| Goal | Example request | Expected output |
| --- | --- | --- |
| Plan only | Draft a shot list without generating images | Framing, movement and locations |
| Test shoot | Take a test pair | One face-and-hands close-up and one full-length frame |
| Full series | Shoot the full set with the agreed styling | Seven separate 9:16 portraits with freely planned shots |
| Selected shots | Shoot A07, A01 and A04 in that order | Three images in the requested order |
| Color proof | Compare three grades on one source image | Three versions, then a pause for your choice by default |
| Repair | Fix only the left hand in frame two | Other frames stay intact |

**Assigning references**

- With only a face photo, the skill fills in the body creatively. The standing target is roughly 7.5–8 head lengths. A face cannot establish actual height or measurements. Attach a full-body photo and request original proportions when they matter.
- Specify clothing, footwear, bags, fingernails and toenails independently. An outfit model contributes clothing only. If accessories are unspecified, the skill selects a set and tracks design, count and placement. You can request “no bag” or “no added accessories.”
- F02 defaults to candid phone photos taken by a friend. A freely planned series typically uses 3–5 nearby spots along one route. To stay in one place, ask for “every frame at the wooden table by the window.”
- A new shoot does not automatically inherit the last test count or person. For a continuation, identify the earlier set and the frames to reuse.

## Shot library

Explicit shot IDs default to strict hybrid framing. A01–A07 include diagrams and notes. A08–A13 include notes only. **To reproduce A01–A07, request that range explicitly.** A standard seven-frame shoot uses a fresh shot list.

| ID | Framing and action | Check |
| --- | --- | --- |
| A01 | Chin resting on both hands | Elbow support |
| A02 | Rest cheek and offer phone | Hand assignment |
| A03 | Cheek in hand with flowers | Foreground overlap |
| A04 | Lean on a corridor counter | Balance and soles |
| A05 | Bench from above | Seat contact and perspective |
| A06 | Seated sideways by a window | Bent and extended legs |
| A07 | Head turn by a stone wall | Shoulder contact |
| A08 | Crouched mirror selfie | Reflected sides |
| A09 | Turn beside a magazine rack | Shoulder and neck rotation |
| A10 | Crouch beside magazines | Elbow on knee |
| A11 | Lower-left street composition | Negative space |
| A12 | Shade eyes and look down | Finger shadows |
| A13 | Arms folded at night | Relaxed shoulders |

~~~text
$fashion-portrait-series
Shoot A04, A06 and A07 in hybrid mode. Keep camera position and weight distribution.
Adapt the setting to an art gallery. Closed lips, no bag. Adjust the hands naturally.
~~~

`hybrid` uses composition diagrams, `text` uses written cues and `image` uses original angle photos supplied locally. Missing visual references fall back to text. See [managing shots](references/angles.md).

## Color grading

By default the skill selects one look for the series based on the person, fabric reflections, lighting and surroundings. Describe a preference like “warmer, but keep white fabric neutral” or choose a code and intensity.

| ID | Look | Visual cues |
| --- | --- | --- |
| C01 | Phone camera | Neutral contrast and ambient light |
| C02 | Airy Japanese | Bright midtones and cool shadows |
| C03 | Creamy Korean | Warm whites and gentle shadows |
| C04 | French film | Gold highlights and olive shadows |
| C05 | Cool urban | Steel blues with neutral skin |
| C06 | Vintage Hong Kong | Amber lamps and deep teal |
| C07 | Direct flash | Bright foreground and short hard shadows |
| C08 | Cinematic | Mixed warm and cool light |
| C09 | Fashion editorial | Distinct fabric and metal highlights |
| C10 | Documentary | Restrained saturation and natural contrast |

**Intensity**　L0 original light · L1 subtle · L2 moderate · L3 pronounced · L4 strong

~~~text
$fashion-portrait-series
Compare C03-L2, C04-L1 and a blend of C10 70% + C04 30% on this source image.
Change only color. Preserve expression, hands, fabric folds and crop.
Pay special attention to skin tone and white fabric.
~~~

Blend percentages express creative intent. Generative edits can shift details. For fixed pixel positions, explicitly allow local curve processing and use the script below. Curves cannot recover missing skin texture. Actual C07 flash lighting requires permission for a single-look shoot. See the [grading workflow](references/photo43.md).

## Review and repairs

1. **Thumbnail** — Check head and shoulder balance, waistline, foot size and cropping.
2. **Full frame** — Trace shoulders, hips, knees and ankles. For walking shots, check heel lift, toe contact and shadows.
3. **Native resolution** — Inspect facial features, skin texture, palms, grip, seams and jewelry. Mark occluded areas as unverified.
4. **Whole series** — Align similar views to compare build, shoe shape, accessory placement, lighting, color and repeated poses.

~~~text
Repair A04 only. The subject’s left wrist twists unnaturally around the phone.
Correct thumb placement and grip. Preserve face, stride, bag strap, setting and grade.
Keep the original file and compare the result against A07.
~~~

Scripts flag possible issues from human annotations. Visual review is still required. See [four review passes](references/control44.md), [hands and contact](references/contact.md) and the [delivery checklist](references/review.md).

## Scripts and troubleshooting

Run from the skill directory and replace example input paths with your files. Planning commands print reference assignments without generating images.

~~~sh
python scripts/angles.py list
python scripts/angles.py catalog
python scripts/angles.py plan --model ../person.png --outfit ../look.jpg --ids A04 A07 --mode hybrid --proportion original --grade C04-L2
~~~

**Optional local proof** — Use an RGB sRGB source and a new output directory.

~~~sh
python scripts/proof44.py ../source.png ../proofs --grade-test C03 C10 C04 --level L2
~~~

| Symptom | What to try |
| --- | --- |
| Codex cannot find the skill | Check that SKILL.md sits directly in the skill folder, without an extra ZIP directory. |
| Only two frames | “Test” defaults to two. Request “a full series of seven separate vertical images.” |
| Missing angle photos | Use hybrid guides or add your own local references using the shot library instructions. |
| A long skirt makes the figure look short | Supply a full-length reference. Check the hem, supporting foot and sole perspective before repairing that frame. |

**Privacy** — Use references you have permission to use. Keep personal photos, outputs and logs outside the repository. `angles.py add` copies a photo and writes shot metadata. Inspect staged changes before sharing. Image processing depends on the connected service, so the complete workflow may use online tools.
