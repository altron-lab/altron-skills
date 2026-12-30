# Rule list and thresholds

An error forces a rewrite. A flag forces a rewrite of that part, unless reading both posts shows a difference you can quote. A warning is read and judged. "By" says who finds it, the script or a reader.

## Facts

| Rule | Severity | Trigger | Fix | By |
|---|---|---|---|---|
| unsupported-figure | error | number or claim not in supplied facts | Ask for the source, or cut | Script for digits, reader for words |
| stretched-finding | error | a result for one group told as true for all | Name the group | Reader |
| pasted-evidence | warn 9 words, error 14 | long verbatim run from a source, not marked as a quote | Say it in your own words, or quote with the name | Script |
| nameless authority | error | "studies show", "experts say" | Name and year, or cut | Script |
| superlative | error | best, first, only, number one with no basis | The fact behind it | Reader |
| invented scene | error | a story the author cannot confirm | Ask. If it did not happen, drop it | Reader |

## Writing

| Rule | Severity | Trigger | Fix | By |
|---|---|---|---|---|
| contrast frame, "it's not X, it's Y" | error | pattern present, and nobody believed X | State Y | Script |
| "not just X but Y" | warn | pattern present | State Y, or both as plain facts | Script |
| signpost or drum roll | warn | "here's the thing", "let that sink in", "nobody is talking about" | Cut | Script |
| restating-closer | warn | last line opens "In short", "Ultimately", or repeats the point | End one line sooner | Script and reader |
| fragments | warn | 3 or more sentences of 3 words or fewer | Join them | Script |
| ladder-rhythm | warn | 6 or more sentences, length variation under 0.2 | Join two, or let one run | Script |
| uniform-paragraphs | warn | 4 or more paragraphs, variation under 0.15 | Merge two | Script |
| chained-sentence | warn | over 40 words with 3 or more and, but or because | Split at the second idea | Script |
| habitual-triples | warn | 3 or more lists of three | Use the real count | Script |
| repeated transition openers | warn | 2 or more sentences that begin with also, plus, however and the like | Cut them | Script |
| repeated-phrase | warn | same five word phrase twice | Say it once | Script |
| generic sentence | counted | any account in the field could post it | A fact of your own, or cut | Reader |

## Brand and channel

| Rule | Severity | Trigger | Fix | By |
|---|---|---|---|---|
| fear or guarantee | error | fear language, "never again", prevention promise | Say what is done | Script and reader |
| banned word | error | on the brand's never list | The replacement on that list | Script |
| other-brand | error | other company named without a setting that allows it | Take it out, or ask | Script with a list |
| hidden interest | error | promotes the account's own product as if by a neutral person | Say who you are | Reader |
| hashtag-count | warn, error at limit 0 | over the account's limit | Keep the most exact one | Script |
| link-in-body | error | link where this account keeps links out | Move it | Script |
| length | warn, error over a hard platform limit | outside the usual band. The script prints an error at 1.5 times the band, so read that one as a warning | Cut the second best point, if there is one | Script |
| cut line | warn | the words before "see more" do not carry the subject | Move the detail up | Reader |

## Repetition thresholds over the last ten drafts

| Compared | Threshold | How the script measures it |
|---|---|---|
| Whole post | 0.55 | Overlap of content words, 0 for nothing shared and 1 for the same words |
| Opening | 0.5 | The same measure on the first sentence |
| Structure | 0.9 | Order of short, medium and long paragraphs and questions, in posts of 3 paragraphs or more |
| Closing question | 0.6 | Content words of the last question |
| Phrase reuse | 3 times | A four word phrase in this post and two earlier ones |
| Hashtags | 0.6 | Shared tags out of all tags used in the two |
| Same phrase within one post | 3 times | Reader. The script already warns at two for five words |
| Topic | The same point again | Reader. The script does not measure it. Write the new point in one sentence |

These are starting values that tell the script where to point. Tune them on your own posts.

In a very short post a few shared words move the overlap a lot. Read both before acting on a flag for a post under about 30 words.

## Not a fault

| Leave alone | Why |
|---|---|
| A signature opener or sign off the author uses on purpose | It is their mark. Add it to the settings |
| A contrast that corrects a real mix up, such as "the deadline is the 5th and not the 15th" | It informs |
| A quote from a named person that breaks a style rule | It is theirs |
| One short line for weight | Three in a row is the habit |
| A repeated subject with new facts | That is what an account is for |

## Changing a threshold
Note the old value, the new one and the post that caused it. Change one at a time. If a rule is overruled three times, it is wrong for this account. Propose a new value and wait for a yes.
