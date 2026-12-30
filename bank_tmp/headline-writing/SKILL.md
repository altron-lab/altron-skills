---
name: headline-writing
description: Write headlines, subheads, hooks, taglines and call to action button text as a set of distinct options, each built on a different angle, then shortlist the strongest three with reasons. Use when asked for a headline, a better title, a hook, an opening line, a tagline, a slogan, button text, CTA copy, or ten options for this, even when only one headline is wanted.
metadata:
  version: 1.0.1
---

# Headline writing

Ten headlines that all say the same thing are one headline. This skill writes options that differ in angle, tests each one the same way and tells you which to use.

**Source.** Built from the working method of Ali Sheikh ([rankarrow.com](https://rankarrow.com)) on client work.

| File | Holds | Open it |
|---|---|---|
| `references/angles.md` | Nine angles, when each fits, what it needs to be true, how it goes wrong | Step 2 |
| `references/by-place.md` | What changes for page headlines, subheads, search titles, ads, posts, email subjects, taglines and buttons | Step 4 |
| `references/repairs.md` | A before and after for each fault, how to lift a flat list, one full run, how to plan a test | Steps 3 and 5 |
| `scripts/headline_check.py` | Counts length and points at hype, near copies and missing words | Step 3 |

## Ground rules
- **The piece keeps the promise.** A headline that says more than the piece delivers is dropped, however good it sounds.
- **Numbers, names, prices and quotes come from the person.** No figure to hand means no number angle.
- **No fake urgency or scarcity**, and no fear bigger than the facts.
- **Superlatives need a basis** that can be named. Otherwise write the fact that made someone want the word.
- **Do not copy a known line.** If an option echoes a famous slogan or a rival's headline, drop it and say so. Checking that a tagline is free to use is a job for the person and their adviser.
- **Every option is a suggestion** until the person chooses.

**Where the facts come from.** The person, the piece itself, the ad or keyword behind it, then quotes from `voice-of-customer`. If the piece and the person disagree, ask which is right before writing on that fact.

## 0. Settle the job
- [ ] **Where it sits.** Page, search result, ad, post, email, video, button, tagline. The place decides length and how much must be said without help.
- [ ] **Who reads it, and in what state.** Searching, scrolling, comparing, already a customer.
- [ ] **What stands next to it.** Logo, picture, subhead, sender name. A headline can leave out what those already say.
- [ ] **Its source.** For a page behind an ad, the ad's exact words must be in it.
- [ ] **The real limit.** Take it from the platform or the design today. Do not trust a remembered number.
- [ ] **Voice.** The profile from `brand-voice` if there is one.

**Ask only if you cannot continue.** Usually the one missing thing is what the piece really delivers. If nothing is known about the place, assume a page headline and say so.

## 1. Say the one thing first
Write the promise of the piece as one plain sentence nobody would call clever. Then check it.
- [ ] It names what the reader gets or learns.
- [ ] It is true of this piece and not of the whole business.
- [ ] A friend would understand it out loud.

If that sentence cannot be written, the problem is the piece and not the headline. Say so and stop.

That sentence is option number one. Every other option has to beat it.

## 2. Write across angles
Two options for each angle that fits. Skip an angle when there is nothing true to put in it. What each one needs is in `references/angles.md`.

| Angle | The headline leads with | Example for a bookkeeping service |
|---|---|---|
| Outcome | What the reader will have | Your books closed by the 5th of every month |
| Pain | What they will stop putting up with | Stop finding out you are short on tax in January |
| Number | A figure that can be proven | 212 small firms hand us their receipts every week |
| Their question | The words they typed or asked | How much does a bookkeeper cost for a small business? |
| How to | The steps to a result | How to hand over your books in one afternoon |
| Objection | The doubt, answered | Switching bookkeepers takes one call |
| Story | One real moment | The Friday a client found 4,000 in unpaid invoices |
| Old way | What this replaces | The shoebox of receipts is retired |
| Plain | Exactly what it is | Monthly bookkeeping for trades businesses in Leeds |

Numbers and names in the examples are made up for the table. In real work they come from the person.

**When you are stuck**
1. Read the piece again and underline the most specific sentence. It may be a headline already.
2. Write what the customer says the day after it worked.
3. Write what they say the day before they looked for it.
4. Take the best option and remove every word the picture already says.
5. Swap the subject. If it starts with you, start with the thing.

**How many.** Ideally five to nine angles worth writing gives ten or more options. For a button or a small label, four to six are enough. Do not pad the list with rewordings.

## 3. Test every option
Run `python scripts/headline_check.py options.txt --place page` from this skill's folder. Add `--max` with the real limit and `--must` with the ad's words. It counts, and points at hype, near copies and figures. If scripts cannot be run, count by hand.

Then judge each one.

| Test | Pass when | Fault | Fix |
|---|---|---|---|
| Clear | A stranger knows what is on offer in three seconds | A pun, a mood, an inside word | Put the noun back |
| Specific | It could not sit on a competitor's page unchanged | "Better bookkeeping for growing firms" | Add the place, the person, the time or the fact |
| True | The piece delivers what the headline promises | A result the piece only hopes for | Promise what is delivered |
| Theirs | It is about the reader or uses their words | "Introducing our new platform" | Start from what they get |
| Fits | It fits the space without being cut off | The key word is lost at the cut | Move it to the front |

Try one repair on a failed option with `references/repairs.md`. Drop any that still fails Clear or True. Mark the rest with the tests they pass.

**Read the list as a set.**
- [ ] Cover the angle column and name each angle from the words alone. Fault when two rows come out the same. Keep the better one.
- [ ] Read only the first three words of each. Fault when most begin alike. Turn one round.
- [ ] Count the rows with a fact in them. Fault when there is none. Ask for one before writing more.

**Then read them in place.** Put each survivor next to its picture, its subhead and the headline above or below it. Fault when the same word appears twice in a row, when the subhead repeats it, or when it only works for someone who knows the brand.

## 4. Fit the space
Working ranges, not rules. `references/by-place.md` has the detail for each.

| Where | Guide |
|---|---|
| Page headline | Ideally 6 to 12 words |
| Subhead | One or two lines that add what the headline left out |
| Search title | About 50 to 60 characters as a working range, the search phrase near the front. Google sets no limit |
| Ad headline | The platform limit as it stands today, checked by count |
| Post hook | The first line must work before the "see more" cut |
| Tagline | Ideally 3 to 7 words that still mean something without the logo |
| Button | Ideally 2 to 5 words, a verb and what they get |

## 5. Shortlist three
Pick the best three from different angles.

| When two are close, prefer | Because |
|---|---|
| The one a customer would say | It needs no translation |
| The one with a checkable fact | It carries its own proof |
| The one that loses more if you change a word | It is specific |
| The plain one, for a stranger | They have nothing to solve a riddle with |
| The odd one, for people who know you | They already know what you sell |

For each give the reason in one line and what would need to be true for it to win. Recommend one. Offer the other two as a test, and say what the test would teach, such as "does price or speed matter more".

## Leave these out
- A promise the piece does not keep.
- Fake urgency and fake scarcity.
- A question the reader can answer with no.
- Words that sound big and say nothing, such as unlock, elevate, supercharge, revolutionary.
- A dramatic pause before a reveal, and a colon that splits a title in two. Say the thing in one phrase.
- "More than a", "not just a" and other contrast frames.
- Three one word sentences in a row.
- Puns that hide what is on offer. A light one is welcome when the meaning stays clear.
- Holding back the subject to force a click. Name the subject.

## Places people forget
- The headline as it appears in a browser tab, a share preview and an email forward.
- The line break on a phone. Read it broken after the third and fourth word.
- Screen readers and voice. Listen to the line read out, with its symbols and capitals.
- The other headlines on the same page. Five strong ones shouting is worse than one.
- Translation, if the page will be translated. Ask the translator whether the wordplay survives.

## Output format
1. The one plain sentence.
2. A table of options with angle, text, character count and tests passed.
3. The shortlist of three with reasons, and the pick.
4. What would make a better one possible. Usually one fact or one customer quote.

For one headline only, still write across angles, then return the pick, two others and the plain sentence.

## Done when
- Every angle with something true behind it was tried, and the skipped ones are named.
- Nothing on the list fails Clear or True.
- Every figure has a source named by the person.
- The pick has a reason that is about the reader and not about its sound.

## Hand off
| Next | Skill | Give it |
|---|---|---|
| Write the page under it | `copywriting` or `landing-page-copy` | The pick and the plain sentence |
| The plain sentence could not be written | `messaging-framework` | What is known about the offer |
| No customer words to work from | `voice-of-customer` | The product and where people talk about it |
| The person rejected a style | `voice-memory` | Their words |

## Illustration
Headline options for a made up flask. The plain sentence is "It keeps a drink hot or cold while you are out."

| Angle | Option | Verdict |
|---|---|---|
| Plain | Keeps a drink hot or cold while you are out | Clear. Any flask could say it |
| Story | Soup, still hot, at the top of the hill | Clear and pictured. Passes if the flask holds soup that long |
| Number | Hot for [hours] hours | The strongest, once the tested figure is supplied |
| Hype | Elevate your hydration journey | Fails Clear. Dropped |

Pick. The story line for a page with no picture, and the number line as soon as the figure and its test are known.
