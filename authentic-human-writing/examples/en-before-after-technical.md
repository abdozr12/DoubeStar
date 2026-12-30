# EN technical: before / after

Mode: rewrite. Genre: technical. The API is fictional.

## Before

<!-- before:start -->
# Understanding Idempotency Keys: A Comprehensive Guide

In the ever-evolving landscape of modern payment systems, reliability plays a crucial role. Idempotency keys serve as a cornerstone of robust API design, ensuring that operations are performed safely. In this guide, we will delve into how they work and why they matter.

It is important to understand that network failures can occur at any time. When a request times out, the client cannot know whether the payment was created. Consequently, retrying may potentially result in a duplicate charge, highlighting the need for a seamless solution. This is where idempotency keys come in, enabling developers to retry with confidence.

- **Header:** The client sends an `Idempotency-Key` header containing a UUID with `POST /payments`, ensuring uniqueness.
- **Storage:** The key and the response are stored by the server for 24 hours, enabling seamless retries.
- **Same Request:** If the same key is sent with the same body, the stored response is returned, preventing duplicates.
- **Different Body:** If the same key is sent with a different body, a `422` error is returned, ensuring data integrity.
- **In Progress:** If the first request is still being processed, a `409` error is returned, allowing the client to retry later.

Furthermore, it is worth noting that a new key must be generated for each new payment, not for each retry. Additionally, keys are only supported on `POST /payments`.

In conclusion, idempotency keys are not just a technical feature, but a vital component of a reliable payment experience. By leveraging them effectively, developers can unlock the full potential of the API.
<!-- before:end -->

## After

<!-- after:start -->
# Retrying a payment safely

When `POST /payments` times out, you can't tell whether the payment was created. Retry blindly and you may charge the customer twice.

To avoid that, send an `Idempotency-Key` header containing a UUID. Generate it once per payment and reuse it for every retry of that payment. A fresh key on each retry defeats the purpose: the server will treat each one as a new payment.

The server keeps the key and its response for 24 hours. What you get back depends on what it has already seen:

| Same key, and… | Response |
|---|---|
| the same body | the stored response; no second payment |
| a different body | `422` |
| the first request still running | `409`; retry later |

No other endpoint supports the header.
<!-- after:end -->

## Commentary

- **Order.** The reader's problem (a timeout) comes first; the definition disappears into the instruction.
- **Format.** Five bold-label bullets become one sentence of instruction and a lookup table for the three cases.
- **Rule moved up.** "One key per payment, not per retry" was an afterthought, though the whole mechanism depends on it.
- **Question for the author.** What happens when a retry arrives after 24 hours? The draft doesn't say. A first rewrite filled the gap with a guess; it was removed.
- **Signal kept on purpose.** If the rhythm flag remains, that is normal for reference prose, and the sample is short.

## Audit

`python3 scripts/style_audit.py examples/en-before-after-technical.md --section both --genre technical --lang auto`

| Metric | before | after |
|---|---|---|
| words | 249 | 92 |
| sentences | 11 | 8 |
| mean sentence length | 14.4 | 11.5 |
| sentence-length CV | 0.23 | 0.31 |
| min-max length | 7-20 | 6-19 |
| paragraph CV | 0.28 | 0.57 |
| transition openers | 4 | 0 |
| trailing participles | 3 | 0 |
| triads | 0 | 0 |
| nominalizations /100w | 4.0 | 4.3 |
| inflated vocabulary | 8 | 0 |
| MATTR-50 | 0.784 | 0.752 |
| phrase/typography hits | 12 | 0 |
| signals | 6 | 1 |

Remaining signals in after: uniform_rhythm - sentence-length CV 0.31 (usual floor for technical: 0.35)

Diagnostic signals, not a detector verdict. Under 8 prose sentences, rhythm signals are switched off.
