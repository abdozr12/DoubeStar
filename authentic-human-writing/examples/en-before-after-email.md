# EN workplace email: before / after

Mode: rewrite. Genre: email. People and project are fictional.

## Before

<!-- before:start -->
Subject: Important Update Regarding The Billing Migration Timeline

Dear Priya,

I hope this email finds you well. I wanted to reach out to provide you with an important update regarding the billing migration project.

After careful consideration, the decision has been made to move the migration from 12 March to 26 March. This is due to the fact that 2 of the 9 data exports did not pass checksum validation, highlighting the need for additional testing. It is important to note that the budget is not impacted by this change.

Furthermore, this adjustment means that the March month-end close will need to be performed in the old system, ensuring continuity for the Finance team. In order to move forward seamlessly, it would be greatly appreciated if you could confirm by Thursday that this is feasible for your team, as the change freeze begins on Friday.

Please do not hesitate to reach out if you have any questions or concerns. Thank you for your understanding and continued collaboration.

Best regards,
Tom
<!-- before:end -->

## After

<!-- after:start -->
Subject: Billing migration moves to 26 March – OK for month-end?

Hi Priya,

We're moving the billing migration from 12 to 26 March. Two of the nine data exports failed checksum validation, so we need more testing first. The budget doesn't change.

For Finance, it means doing the March close in the old system. Can your team manage that? I need a yes or no by Thursday, because the change freeze starts on Friday.

If it's a problem, or you have questions, just call me.

Thanks,
Tom
<!-- after:end -->

## Commentary

- **News first.** Subject line and first sentence carry the change and the date.
- **The ask** is a question with a deadline and a reason, not "it would be greatly appreciated if".
- **Agency.** "The decision has been made" becomes "we're moving".
- **Kept:** both dates, 2 of 9 exports, checksum validation, budget, March close, Thursday, Friday freeze.

## Audit

`python3 scripts/style_audit.py examples/en-before-after-email.md --section both --genre email --lang auto`

| Metric | before | after |
|---|---|---|
| words | 170 | 86 |
| sentences | 9 | 7 |
| mean sentence length | 17.4 | 10.3 |
| sentence-length CV | 0.42 | 0.39 |
| min-max length | 7-31 | 4-15 |
| paragraph CV | 0.41 | 0.39 |
| transition openers | 1 | 0 |
| trailing participles | 2 | 0 |
| triads | 0 | 0 |
| nominalizations /100w | 5.9 | 4.7 |
| inflated vocabulary | 1 | 0 |
| MATTR-50 | 0.795 | 0.866 |
| phrase/typography hits | 6 | 0 |
| signals | 3 | 0 |

Remaining signals in after: none

Diagnostic signals, not a detector verdict. Under 8 prose sentences, rhythm signals are switched off.
