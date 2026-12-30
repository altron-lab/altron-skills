# conversion-moments

> **Заглушка.** Оригинальный файл `{p}` не был включён в импорт навыка
> (источник: https://github.com/coreyhaines31/marketingskills). Ниже — то, что SKILL.md сообщает об этом файле.
> Если нужны полные таблицы и разборы — их нет локально: не выдумывай цифры и факты,
> которых нет в SKILL.md, а скажи пользователю, что справочник не приложен.

## Что говорит SKILL.md

- For lead gen, look the tool up in `references/conversion-moments.md` and find its real success signal. Every tool is different (a jQuery event, a DOM event, an embed callback, a redirect), and hooking the wrong one silently tracks attempts instead of outcomes. For a custom-coded form, open the submit handler and read it, because the most common silent failure on custom sites is a success branch with no tracking call in it at all. And if the moment is something only the backend knows about (an account created, a lead received by an API), then no browser event exists to detect, and the send has to come from the server. That doesn't only mean building it yourself. The options for a server-originated send run from your own build against the platform APIs to managed tools with a server-side API and SDK that pair the backend event with the browser's click IDs; they're in `references/server-side.md`. And for a moment with no form tool at all, like a phone call or a download, the universal patterns in the assets are the primary answer, not a fallback. Where the free path has a structural ceiling (a cross-origin iframe, whose submission the shipped snippets can often detect but whose lead details stay locked inside it, a checkout on someone else's domain, a moment only a backend knows), say so plainly and name the paths that get past it: the tool's own webhook or native integration (into Meta CAPI, or into Google Ads passing the gclid, as Google matches email only if its tag saw it), a managed tool, or a server-side send. No amount of tag work clears a structural ceiling.
- | How each form, booking, chat, and checkout tool signals success | `references/conversion-moments.md` |
