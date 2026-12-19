# Contribution Guidelines

Thanks for helping to improve this list. This list curates free and legal places where you can actually practice cybersecurity skills, so every addition has to clear a high bar. Questions, or unsure whether a project fits? Open an issue or start a thread in [Discussions](https://github.com/joe-shenouda/awesome-cyber-skills/discussions) before investing time in a pull request.

## What belongs in the main list

An entry qualifies when it gives you an environment in which you can actively perform a cybersecurity exercise. That includes:

- Deliberately vulnerable applications.
- Vulnerable virtual machines, containers and cloud environments.
- Capture the flag platforms with real challenges.
- Reverse engineering, exploit development and malware analysis challenges.
- Digital forensics and incident response investigations.
- Blue team detection, threat hunting and security operations labs.
- Hardware, mobile, internet of things and firmware test environments.

A course qualifies only when it includes executable, hands-on labs. Video-only courses, books, documentation sites, theoretical tutorials, general security blogs, certification preparation without exercises, training directories and commercial platforms without a practical environment do not belong in the main list. If such a resource is still worth keeping, it belongs in [learning-resources.md](learning-resources.md).

## What does not belong

- Content that is unmaintained, archived, deprecated or has no working documentation. Retired projects belong in [archived-projects.md](archived-projects.md).
- Standalone tools, scanners, exploitation frameworks, emulators and fuzzers. This list curates hands-on environments and targets to practise on; if a project is something you point at a target rather than an environment you practise in, it does not belong here.
- Near-duplicates of an entry that is already on the list.
- Anything that needs a paid subscription to reach the exercises, unless the free part is the part you are submitting.

## Maintained versus intentionally complete

A deliberately vulnerable lab is often finished on purpose: the goal is that it stays vulnerable, not that it keeps changing. Judge those on whether the environment still works and whether the documentation is still there, rather than on how recent the last commit is. Judge actively developed projects on maintenance as well.

## Before you open a pull request

- [ ] The project lets you perform a practical exercise, not just read about one.
- [ ] Practicing on it is legal, and the project provides a sandbox, a scope statement or an explicit authorization.
- [ ] The project is either actively maintained or an intentionally complete environment that still works.
- [ ] The link points at the project itself, not at a blog post, a download mirror or a link aggregator.
- [ ] The entry is not already on the list and is not a near-duplicate of an existing entry.
- [ ] You opened it and confirmed that it still works.

## How to submit an entry

1. Fork the repository and create a branch for your change.
2. Add one entry to the matching category, using this format:

   - [Project Name](https://example.com) - Objective description of what the project is and what it lets you practice.

   The name comes first, then the URL, then a dash, then a single sentence that starts with a capital letter and ends with a period. Keep every entry on one line.
3. Place the entry in its category and keep the existing alphabetical order.
4. Run `python scripts/build_contents.py` so the Contents badges and counts match the list.
5. Open a pull request with a title in the form Add Project Name. Describe what the project is in one or two sentences and explain what you can practice on it.

## What gets reviewed

Pull requests are reviewed for scope, curation and formatting. An entry is accepted when it adds something genuinely worth practicing on and is not already covered. Entries that are unmaintained, archived, deprecated, broken or duplicated are removed from the list, and long-running projects are moved to [archived-projects.md](archived-projects.md).

## Reporting a broken or dead link

Open an issue that names the entry and the link. Dead links are removed from the list, and projects that no longer receive updates are moved to [archived-projects.md](archived-projects.md).
