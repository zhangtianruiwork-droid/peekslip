# PeekSlip

**Who can see your birthday gift?** Follow a fictional transfer on BNB Smart Chain through the eyes of a public observer, a proving service and someone who receives a screenshot.

[Try the lesson](https://zhangtianruiwork-droid.github.io/peekslip/) · [中文版](https://zhangtianruiwork-droid.github.io/peekslip/#zh) · [Watch the 49-second demo](https://zhangtianruiwork-droid.github.io/peekslip/pitch.html)

## Why this exists

“Private” is easy to misunderstand when an app shows one confirmation screen. A first-time user may assume that everyone sees the same thing, or that nobody can see any details. PeekSlip holds one gift constant and changes who is looking. Each choice changes the receipt immediately.

1. Start with the four public fields of a normal token transfer. Switch to **AnomaPay shielded** and look again.
2. Select **Proving service**. See why temporary access to payment details does not confer permission to spend.
3. Open **Pool edges** to distinguish deposits, internal transfers and withdrawals.
4. Choose **Screenshot**. Cover the four fields one at a time. Even after the counter hits zero, the birthday label remains.
5. Answer three questions with explanations. Switch between English and simplified Chinese using the top button.

## Model and limits

| Example | Fields available to this viewer | What to remember |
| --- | --- | --- |
| Public token transfer, public observer | Both wallet addresses, token and amount | An address alone does not provide a real name. |
| Internal shielded transfer, public observer | None of the four directly | Protocol activity remains visible. |
| Internal shielded transfer, proving service | Details of the four fields during processing | The service and its data center process submitted witness data. |
| Sender shares a simulated screenshot | Whatever the sender leaves in the image | Labels and context can give more away. |

The deposit or withdrawal wallet can be public. The lesson does not model swaps, network metadata, every inference by third parties, or arbitrary screenshots. Addresses are abbreviated fictional examples. The paper slip is an illustration, never a payment confirmation.

This is an independent educational entry for the **AnomaPay** track of the BNB Privacy Hackathon. It teaches the documented privacy model without using a live SDK, account, wallet, tokens, or transactions. It does not generate proofs or redact real images. No affiliation with Anoma or BNB Chain is implied.

## Run and verify

Download and open `index.html` directly in a modern browser. The interactive lesson has no runtime dependencies, tracking, storage or API calls. The documentation links open external websites only when selected. To run the optional tests with Python and Playwright installed, use the following commands.

```sh
python -m pip install playwright
python -m playwright install chromium
python test_peekslip.py
```

The checks use Chromium offline at 1366, 920, 390 and 320 pixels wide, in both languages. They verify visibility, the disabled prover state, pool boundaries, screenshot toggles, quiz scoring, restart, source links, keyboard dismissal and layout width.

## References

The model follows Anoma's [network overview](https://docs.anoma.net/anoma-pay-introduction), [privacy guarantees](https://docs.anoma.net/anoma-pay-privacy-guarantees) and [trust model](https://docs.anoma.net/anoma-pay-trust-model) as reviewed on 26 December 2026. Check current documentation if the infrastructure changes.

**AI disclosure** — OpenAI Codex assisted with research, writing, implementation, tests and production of the captioned walkthrough. The demonstration uses actual states of this local application and fictional data. No user study or live deployment of payment contracts is claimed.
