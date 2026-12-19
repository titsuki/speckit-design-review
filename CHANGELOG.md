# New in 0.2.1:

+ Improvements:
    + Update the `$bump-version` skill to use a fine-grained token scoped to this repository and stop remote writes if access is denied. Document the required permissions for maintainers. [2f7f2bd]
+ Removals:
    + None.
+ Additions:
    + None.
+ Fixes:
    + None.

The design review and translation commands behave as they did in 0.2.0.

https://github.com/titsuki/speckit-design-review/tree/0.2.1

# New in 0.2.0:

+ Improvements:
    + Identify the source of the 13 question groups and explain how to preserve the original wording and attribution when editing the guide. [1e1ab00] [00a2c75]
+ Removals:
    + Remove the separate translation API and its credentials. The reviewing agent now translates the saved English report into Japanese. [fbb4b55]
+ Additions:
    + Review a Spec Kit feature automatically or through a resumable interview. Follow design decisions back to requirements, implementation tasks and evidence. [64eb70a]
    + Save the authoritative review in `design-review.en.md` and the Japanese translation in `design-review.ja.md`. Reuse current translations and protect manual edits. [64eb70a]
    + Let Spec Kit Memory build a project index from English reviews without including interview logs or handwritten notes. [64eb70a]
    + License the project's original code and documentation under Apache 2.0. [00a2c75]
    + Prepare releases with the repository's `$bump-version` skill and check that the Spec Kit version matches the changelog, bump branch and release tag. [b610d49]
+ Fixes:
    + Include the local translation helper so a fresh checkout can run the review command. [6bf52cd]

https://github.com/titsuki/speckit-design-review/tree/0.2.0
