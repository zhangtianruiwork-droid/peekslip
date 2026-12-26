# PeekSlip

**Who can see your birthday gift?** Follow a fictional transfer on BNB Smart Chain through the eyes of a public observer, a proving service and someone who receives a screenshot.

[Try the lesson](https://zhangtianruiwork-droid.github.io/peekslip/) · [中文版](https://zhangtianruiwork-droid.github.io/peekslip/#zh) · [Watch the 60-second demo](https://zhangtianruiwork-droid.github.io/peekslip/pitch.html)

![The same gift with a shielded on-chain view and an exposed screenshot](card.png)

## Why this exists

“Private” is easy to misunderstand when an app shows one confirmation screen. A first-time user may assume that everyone sees the same thing, or that nobody can see any details. PeekSlip holds one gift constant and changes who is looking. Each choice changes the receipt immediately.

1. Start with the four public fields of a normal token transfer. Switch to **AnomaPay shielded** and look again.
2. Select **Proving service**. See why temporary access to payment details does not confer permission to spend.
3. Open **Pool edges** to distinguish deposits, internal transfers and withdrawals.
4. Choose **Screenshot**. Cover the four fields one at a time. Even after the counter hits zero, the birthday label remains.
5. Open **Redact locally**. Run the detector on the built-in sample and compare its suggestions with the original. Can you spot the missed timestamp from the video? Drag to cover it. Tap individual suggestions to remove them. Review the entire image and save a flattened PNG.
6. Answer three questions with explanations. Switch between English and simplified Chinese using the top button.

## Model and limits

| Example | Fields available to this viewer | What to remember |
| --- | --- | --- |
| Public token transfer, public observer | Both wallet addresses, token and amount | An address alone does not provide a real name. |
| Internal shielded transfer, public observer | None of the four directly | Protocol activity remains visible. |
| Internal shielded transfer, proving service | Details of the four fields during processing | The service and its data center process submitted witness data. |
| Sender shares a simulated screenshot | Whatever the sender leaves in the image | Labels and context can give more away. |

The deposit or withdrawal wallet can be public. The lesson does not model swaps, network metadata, every inference by third parties, or arbitrary screenshots. Addresses are abbreviated fictional examples. The paper slip is an illustration, never a payment confirmation.

This is an independent educational entry for the **AnomaPay** track of the BNB Privacy Hackathon. It teaches the documented privacy model without using a live SDK, account, wallet, tokens, or transactions. It does not generate proofs. The separate local editor works on the sample or an image you explicitly select. No affiliation with Anoma or BNB Chain is implied.

## Detector

**Why inspect a picture locally?** Imagine a help desk asks for a screenshot. By the time a remote filtering service sees it, the original has already left the device. PeekSlip suggests covers before that upload, without sending pixels to an inference server. The user can keep the evidence needed to diagnose the issue.

The browser measures contrast along each row, groups adjacent edges and extracts ten features of each candidate region. A decision tree trained on 2,400 synthetic strips predicts which shapes resemble text. It does not transcribe the words, determine whether a detail is sensitive or recognise faces or codes. Analysis uses an image with a longest side of at most 1,400 pixels. Solid covers are drawn at the original resolution.

**Local evaluation.** A separate 400-strip check used new sample phrases, three different requested font families, light and dark backgrounds, and 10–80 px lettering. A strip contains one line of text or decorations. Font substitution and rendering vary across devices. These are controlled synthetic examples only.

| Measurement | Observed result |
| --- | --- |
| Text strips with at least one suggested cover | 199 of 200 |
| Text strips with every foreground pixel covered | 196 of 200 |
| Decorative strips triggering a suggestion | 1 of 200 |

A hit can leave part of a word exposed. Complex screens, handwriting, notifications, low contrast and mixed scripts can produce misses. Always check the entire image before saving and inspect the exported copy before sharing. Any edit resets the review checkbox. Closing the editor clears its working canvas. Keep keys, recovery phrases and other secrets out of the tool.

**Next evaluation.** Compare manual masking with assisted review on fictional help tickets in both languages. Measure exposed fields, completion time and whether the support question remains answerable. This pilot has not been run.

## Run and verify

Download and open `index.html` directly in a modern browser. The interactive lesson has no runtime dependencies, tracking, storage or API calls. The documentation links open external websites only when selected. To run the optional tests with Python and Playwright installed, use the following commands.

```sh
python -m pip install playwright scikit-learn
python -m playwright install chromium
python test_peekslip.py
python train_detector.py
```

The checks use Chromium offline at 1366, 920, 390 and 320 pixels wide, in both languages. They verify visibility, the disabled prover state, pool boundaries, screenshot toggles, quiz scoring, restart, source links, keyboard dismissal and layout width.

The tests also open a temporary synthetic image, drag masks using mouse and simulated touch, reject invalid files and check the exported pixels and unmodified input. The editor accepts PNG, JPEG or WebP files up to 12 MiB, 16 million pixels and 8,192 pixels per side. The exported PNG has no editable layers.

The evaluation script checks the embedded tree by default. To train a new tree, run `python train_detector.py --write` on a working copy. This changes the model in `index.html` and reruns the held-out evaluation. The browser needs no Python packages to use PeekSlip.

## References

The model follows Anoma's [network overview](https://docs.anoma.net/anoma-pay-introduction), [privacy guarantees](https://docs.anoma.net/anoma-pay-privacy-guarantees) and [trust model](https://docs.anoma.net/anoma-pay-trust-model) as reviewed on 26 December 2026. Check current documentation if the infrastructure changes.

**AI disclosure** — OpenAI Codex assisted with research, writing, implementation, tests and production of the captioned walkthrough. The demonstration uses actual states of this local application and fictional data. No user study or live deployment of payment contracts is claimed.
