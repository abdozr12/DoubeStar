# EN essay: before / after

Mode: rewrite. Genre: essay. The café and its figures are fictional; treat them as the source facts.

## Before

<!-- before:start -->
# Embracing The Power Of Repair: Why Community Workshops Matter

In today's fast-paced world, the culture of repair has become more important than ever. Community workshops stand as a testament to the resilience of local people, highlighting the importance of sustainability. The Marlow Repair Café is a prime example of this vibrant movement, showcasing what communities can achieve together.

The café's results are truly impressive and demonstrate its significant impact. In 2025, 412 items were brought in, and 251 of them were successfully repaired, representing a success rate of 61%. Moreover, this achievement was made possible by 14 dedicated volunteers, who meet on the first Saturday of every month. Furthermore, volunteers report that some visitors return with nothing to fix, underscoring the social value of the initiative.

However, it is important to note that challenges remain. Of the 161 items that were not repaired, 90 failed because parts were not available. Additionally, 43 items had glued or sealed cases that could not be opened without breaking them, illustrating the complexities of modern design. The remaining 28 items were beyond the skills of the volunteers present, emphasizing the need for training.

Many people argue that repair is declining because skills have been lost. However, the challenge is not just about skills, but about design, policy, and awareness. Manufacturers play a crucial role in fostering repairability. Rules that favor screws over glue and keep spare parts on sale could potentially enhance outcomes.

In conclusion, community repair is not merely a hobby, but a transformative force for sustainability. By embracing collaboration, innovation, and responsibility, we can unlock the full potential of repair and pave the way for a brighter future.
<!-- before:end -->

## After

<!-- after:start -->
# What stops a repair

In 2025, 412 broken things came through the Marlow Repair Café, and 251 of them left working. That's 61 percent, managed by fourteen volunteers who meet on the first Saturday of the month.

The other 161 are more interesting. In 90 cases nobody could get the part. Another 43 had cases glued or sealed shut, so opening them meant breaking them. Only 28 were beyond the skill of whoever was at the table that day.

People like to say that repair is dying because we've forgotten how to do it. The café's own tally says otherwise: skill accounted for about one failure in six. The rest had been settled long before anyone walked through the door, by whoever chose glue over screws or let the spare parts go off sale. You can train a volunteer to solder. You can't train them to fit a part that nobody sells.

None of this makes the Saturdays pointless. Some visitors come back with nothing to fix, which says something about what else the place is for. But if the aim is to get more than 61 percent of things working again, extra volunteers will only go so far. Two dull rules would do more: screws instead of glue, and spare parts that stay on sale.
<!-- after:end -->

## Commentary

- **Structure.** The draft gives equal space to praise, results and obstacles. The rewrite is built around the figures the draft buried: why 161 repairs failed.
- **Position.** "Skills, design, policy, and awareness" becomes a claim the numbers support: skill explains 28 of 161 failures.
- **Cut as empty.** "Transformative force", "vibrant movement", "brighter future", and the sustainability claims, which had no evidence behind them.
- **Derived figure.** "About one failure in six" is 28 / 161 = 17%.
- **Caught in pass 4.** A first version had "a dead lamp or a silent radio". It read well and wasn't in the source, so it went.

## Audit

`python3 scripts/style_audit.py examples/en-before-after-essay.md --section both --genre essay --lang auto`

| Metric | before | after |
|---|---|---|
| words | 267 | 212 |
| sentences | 17 | 15 |
| mean sentence length | 15.7 | 14.1 |
| sentence-length CV | 0.25 | 0.39 |
| min-max length | 8-22 | 6-26 |
| paragraph CV | 0.21 | 0.3 |
| transition openers | 6 | 0 |
| trailing participles | 6 | 0 |
| triads | 2 | 0 |
| nominalizations /100w | 4.9 | 0.0 |
| inflated vocabulary | 9 | 0 |
| MATTR-50 | 0.846 | 0.884 |
| phrase/typography hits | 14 | 0 |
| signals | 6 | 1 |

Remaining signals in after: uniform_rhythm - sentence-length CV 0.39 (usual floor for essay: 0.45)

Diagnostic signals, not a detector verdict. Under 8 prose sentences, rhythm signals are switched off.
