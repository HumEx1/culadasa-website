# Where next: leading readers on from a page

Added 4 December 2026 at the owner's request. It describes how the end of each page on the redesign leads readers on, so that every page does it the same way.

## The idea

When someone finishes a teaching, the next step should keep them in the subject they just read rather than send them back to where they started. So a learning page ends with **Where next**: more on the same topic, always in the same order.

1. **Watch:** his videos on the topic.
2. **Listen:** his recordings on the topic.
3. **Read:** where the topic is in *The Mind Illuminated*, by chapter.
4. **Search:** everything he said about it.

Each category heading opens the **ranked list** for that category on the topic's page (most mentions first). Under the heading, up to three items are shown, so a reader can go straight to one teaching.

## Three kinds of page

| Kind | Pages | How it ends |
|---|---|---|
| **Learning** | The essays, the ten stages and each stage, the topic pages, the video pages, the handouts | **Where next**, as above, on the page's topic |
| **Hub** | Start here, Learn, Library, Videos, Audio, Writings, Search | No topic block: these pages are already the ways in. One short line to the next hub |
| **Reference** | The Book, About, Teachers, Testimonials, Conversations | Fixed next steps that suit the page, for example The Book → the ten stages and finding a teacher; About → Start here |

## The rules

- **One topic per learning page.** It is set in `WHERE_NEXT_TOPIC` in `tools/build_redesign.py`. Where a page covers two topics (Mindful Awareness vs Dullness is about attention and awareness, and about dullness), one is chosen; the teachers are asked to confirm the choices.
- **At least three mentions.** An item is listed only if he mentions the topic at least three times in it (`WHERE_NEXT_MIN`). This keeps out recordings that touch the topic only in passing. If no item reaches three, the category says so and still links to its ranked list. The cutoff is to be reviewed once more pages have it.
- **Up to three items** in each category, in ranked order.
- **The book by chapter.** Book pages come from the index of the 2015 first edition (final draft) in `redesign/data/book.json`. Each page carries its chapter, and each chapter's full title comes from the book's own running headers, for example "Stage Four: Continuous Attention and Overcoming Gross Distraction and Strong Dullness". The contents, glossary and notes are left out. Chapters are listed by how many pages mention the topic. On the topic pages, The Book now lists every chapter with its page numbers.
- **The data** comes from the topic pages (`redesign/data/topic_pages.json`, built by `tools/build_topic_pages.py`; see `docs/TOPICS.md`), so Where next updates whenever the topics are rebuilt.
- **Look:** the style of the ten stages page: thin rules, gold labels, teal arrows, no boxes or filled buttons.

## Where it is now

- Live on one page as the working example: Mindful Awareness vs Dullness (topic: attention and awareness). It replaces that page's earlier next-step row.
- Not yet on the other learning pages; that waits for the teachers' topic choices below.

## Pros and cons

| For | Against |
|---|---|
| Readers stay in the subject they just read | Each learning page needs a topic chosen, and some pages fit two |
| One pattern on every learning page, easy to learn | Matches come from counting his words, so a list can include a talk that is only loosely on the topic; the three-mention minimum and teachers' picks limit this |
| Built from data the site already has; no hand-picking per page | It lengthens the end of each page, most on phones, where the four categories stack |
| Brings his audio and video forward, which are otherwise found only through the Library | It overlaps with any next-step link placed elsewhere on the same page, so the two have to be decided together |

## Where the teachers' help is needed

- Choose the topic for each learning page (essays, handouts, stage pages, video pages).
- Check the top items listed under Watch, Listen and Read for each topic, and replace any that are not really about it with a better choice. Chosen items would then be shown first, marked "Chosen by the teachers", as the stage videos are.
- Say whether three mentions is the right minimum.
