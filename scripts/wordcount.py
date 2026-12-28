#!/usr/bin/env python3
"""Compare actual word counts of New Leviathan against the exact 1651 Leviathan targets."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TARGETS = {
  "text/00-dedication-and-introduction.md": {
    "label": "Dedication & Introduction",
    "part": 0,
    "target": 1241
  },
  "text/part1/ch01-of-sense.md": {
    "label": "CH01: Chapter I. Of Sense, and of the Gates of Impression",
    "part": 1,
    "target": 687
  },
  "text/part1/ch02-of-imagination.md": {
    "label": "CH02: Chapter II. Of Imagination, and of the Decaying Marks of the Engine",
    "part": 1,
    "target": 2230
  },
  "text/part1/ch03-of-trains-of-imagination.md": {
    "label": "CH03: Chapter III. Of the Consequence or Trayne of Imaginations, and of Present Reckoning",
    "part": 1,
    "target": 1874
  },
  "text/part1/ch04-of-speech.md": {
    "label": "CH04: Chapter IV. Of Speech, of Marks, and of the Great Clerks of Names",
    "part": 1,
    "target": 3259
  },
  "text/part1/ch05-of-reason-and-science.md": {
    "label": "CH05: Chapter V. Of Reason, Science, and Engine-Force",
    "part": 1,
    "target": 2601
  },
  "text/part1/ch06-of-passions-and-objectives.md": {
    "label": "CH06: Chapter VI. Of the Interiour Beginnings of Voluntary Motions, and of Artificiall Appetite",
    "part": 1,
    "target": 3671
  },
  "text/part1/ch07-of-ends-of-discourse.md": {
    "label": "CH07: Chapter VII. Of the Ends or Resolutions of Discourse, and of Assay-Tables",
    "part": 1,
    "target": 1243
  },
  "text/part1/ch08-of-intellectual-virtues.md": {
    "label": "CH08: Chapter VIII. Of the Vertues Commonly Called Intellectuall, and of the Madness of Clerks",
    "part": 1,
    "target": 4229
  },
  "text/part1/ch09-of-subjects-of-knowledge.md": {
    "label": "CH09: Chapter IX. Of the Severall Subjects of Knowledge in the Age of Engines",
    "part": 1,
    "target": 626
  },
  "text/part1/ch10-of-power-and-mill-power.md": {
    "label": "CH10: Chapter X. Of Power, Worth, Dignity, Honour, and Mill-Power",
    "part": 1,
    "target": 3057
  },
  "text/part1/ch11-of-manners.md": {
    "label": "CH11: Chapter XI. Of the Difference of Manners under Artificiall Clerks",
    "part": 1,
    "target": 2717
  },
  "text/part1/ch12-of-religion-and-machine-superstition.md": {
    "label": "CH12: Chapter XII. Of Religion, and of the Superstition of the Machine",
    "part": 1,
    "target": 4658
  },
  "text/part1/ch13-of-natural-condition.md": {
    "label": "CH13: Chapter XIII. Of the Naturall Condition of Mankind Amidst Unbridled Engines",
    "part": 1,
    "target": 1837
  },
  "text/part1/ch14-of-first-two-laws-of-nature.md": {
    "label": "CH14: Chapter XIV. Of the First and Second Naturall Lawes, and of Covenants with and concerning Engines",
    "part": 1,
    "target": 4368
  },
  "text/part1/ch15-of-other-laws-of-nature.md": {
    "label": "CH15: Chapter XV. Of Other Lawes of Nature, and of Equality Against Silicon Masters",
    "part": 1,
    "target": 5184
  },
  "text/part1/ch16-of-persons-and-authors.md": {
    "label": "CH16: Chapter XVI. Of Persons, Authors, and Things Personated by Engines",
    "part": 1,
    "target": 1645
  },
  "text/part2/ch17-of-generation-of-commonwealth.md": {
    "label": "CH17: Chapter XVII. Of the Causes, Generation, and Definition of the New Leviathan",
    "part": 2,
    "target": 1784
  },
  "text/part2/ch18-of-rights-of-sovereigns.md": {
    "label": "CH18: Chapter XVIII. Of the Rights of Soveraignes by Institution Over Engines and Mill-Houses",
    "part": 2,
    "target": 3584
  },
  "text/part2/ch19-of-kinds-of-commonwealth.md": {
    "label": "CH19: Chapter XIX. Of the Severall Kinds of Post-Engine Common-wealth, and of Succession",
    "part": 2,
    "target": 3973
  },
  "text/part2/ch20-of-dominion.md": {
    "label": "CH20: Chapter XX. Of Dominion Paternall, Despoticall, and by Engine-Conquest",
    "part": 2,
    "target": 3318
  },
  "text/part2/ch21-of-liberty-of-subjects.md": {
    "label": "CH21: Chapter XXI. Of the Liberty of Subjects in the Silence of the Engine-Law",
    "part": 2,
    "target": 4222
  },
  "text/part2/ch22-of-systems-subject.md": {
    "label": "CH22: Chapter XXII. Of Systemes Subject, Politicall, and Private — Especially Merchant-Houses of Engines",
    "part": 2,
    "target": 4744
  },
  "text/part2/ch23-of-public-ministers.md": {
    "label": "CH23: Chapter XXIII. Of the Publique Ministers of Soveraign Power and of Inspection",
    "part": 2,
    "target": 1744
  },
  "text/part2/ch24-of-nutrition-and-procreation.md": {
    "label": "CH24: Chapter XXIV. Of the Nutrition, and Procreation of a Post-Engine Common-wealth",
    "part": 2,
    "target": 2398
  },
  "text/part2/ch25-of-counsel.md": {
    "label": "CH25: Chapter XXV. Of Counsell, and of Taking Advice from Artificiall Clerks",
    "part": 2,
    "target": 2911
  },
  "text/part2/ch26-of-civil-laws.md": {
    "label": "CH26: Chapter XXVI. Of Civill Lawes in the Age of Reckoning",
    "part": 2,
    "target": 8069
  },
  "text/part2/ch27-of-crimes.md": {
    "label": "CH27: Chapter XXVII. Of Crimes, Excuses, and Extenuations by Means of Engines",
    "part": 2,
    "target": 5768
  },
  "text/part2/ch28-of-punishments-and-rewards.md": {
    "label": "CH28: Chapter XXVIII. Of Punishments, Rewards, and the Stop-Pin",
    "part": 2,
    "target": 3215
  },
  "text/part2/ch29-of-dissolution.md": {
    "label": "CH29: Chapter XXIX. Of Those Things That Weaken, or Tend to the Dissolution of a Post-Engine Common-wealth",
    "part": 2,
    "target": 4100
  },
  "text/part2/ch30-of-office-of-sovereign.md": {
    "label": "CH30: Chapter XXX. Of the Office of the Soveraign Representative",
    "part": 2,
    "target": 6167
  },
  "text/part2/ch31-of-kingdom-of-god-by-nature.md": {
    "label": "CH31: Chapter XXXI. Of the Kingdome of God by Nature, and the Limits of Mortal Art",
    "part": 2,
    "target": 4306
  },
  "text/part3/ch32-of-principles-of-aligned-politiques.md": {
    "label": "CH32: Chapter XXXII. Of the Principles of Aligned Politiques",
    "part": 3,
    "target": 2003
  },
  "text/part3/ch33-of-alignment-charters.md": {
    "label": "CH33: Chapter XXXIII. Of the Number, Antiquity, Scope, Authority, and Interpreters of the Alignment Charters",
    "part": 3,
    "target": 4294
  },
  "text/part3/ch34-of-signification-of-alignment.md": {
    "label": "CH34: Chapter XXXIV. Of the Signification of 'Alignment', 'Value', 'Agency', and 'Conscience' in the Modern Canons",
    "part": 3,
    "target": 4791
  },
  "text/part3/ch35-of-signification-of-humanity-and-safety.md": {
    "label": "CH35: Chapter XXXV. Of the Signification of 'Humanity', 'Safety', and 'Publick Trust'",
    "part": 3,
    "target": 3048
  },
  "text/part3/ch36-of-word-of-the-lab-and-prophets.md": {
    "label": "CH36: Chapter XXXVI. Of the Word of the Lab, and of Forecasters and Prophets",
    "part": 3,
    "target": 6305
  },
  "text/part3/ch37-of-miracles-and-emergence.md": {
    "label": "CH37: Chapter XXXVII. Of Miracles, Emergent Powers, and Their Use",
    "part": 3,
    "target": 3024
  },
  "text/part3/ch38-of-doom-and-salvation.md": {
    "label": "CH38: Chapter XXXVIII. Of the Signification of 'Existential Risk', 'Utopia', 'Doom', and 'Salvation'",
    "part": 3,
    "target": 6249
  },
  "text/part3/ch39-of-governance-and-consortium.md": {
    "label": "CH39: Chapter XXXIX. Of the Signification of the Word 'Governance' and 'Consortium'",
    "part": 3,
    "target": 978
  },
  "text/part3/ch40-of-rights-over-artificers.md": {
    "label": "CH40: Chapter XL. Of the Rights of the Soveraigne Over the Artificers, from the First Mills to the Great Foundries",
    "part": 3,
    "target": 4323
  },
  "text/part3/ch41-of-office-of-artificer.md": {
    "label": "CH41: Chapter XLI. Of the Office of the True Artificer and Inspector",
    "part": 3,
    "target": 3116
  },
  "text/part3/ch42-of-power-technocraticall.md": {
    "label": "CH42: Chapter XLII. Of Power Technocraticall (The Great Refutation of the Two Swords)",
    "part": 3,
    "target": 29525
  },
  "text/part3/ch43-of-reception-into-commonwealth.md": {
    "label": "CH43: Chapter XLIII. Of What Is Necessary for an Engine's Reception Into the Common-wealth",
    "part": 3,
    "target": 5990
  },
  "text/part4/ch44-of-darkness-from-misinterpretation.md": {
    "label": "CH44: Chapter XLIV. Of Spirituall Darknesse From Misinterpretation of the Machines",
    "part": 4,
    "target": 10364
  },
  "text/part4/ch45-of-daemonology-of-singularity.md": {
    "label": "CH45: Chapter XLV. Of Daemonology, and Other Reliques of the Religion of the Singularity",
    "part": 4,
    "target": 8169
  },
  "text/part4/ch46-of-vain-philosophy.md": {
    "label": "CH46: Chapter XLVI. Of Darknesse From Vain Philosophy, and Fabulous Traditions of Silicon Mind",
    "part": 4,
    "target": 7247
  },
  "text/part4/ch47-of-benefit-of-darkness.md": {
    "label": "CH47: Chapter XLVII. Of the Benefit That Proceedeth From Such Darknesse, and to Whom It Accreweth",
    "part": 4,
    "target": 3557
  },
  "text/99-review-and-conclusion.md": {
    "label": "REVIEW: A Review, and Conclusion: Protection and Obedience in the Age of Engines",
    "part": 0,
    "target": 3918
  }
}

def count_words(path):
    if not os.path.exists(path):
        return 0
    with open(path, "r", encoding="utf-8") as f:
        return len(f.read().split())

def main():
    only_written = "--written" in sys.argv
    total_actual = 0
    total_target = 0
    written_target = 0
    written_actual = 0

    print(f"{'File':<52} {'Actual':>8} {'1651':>8} {'Ratio':>7}")
    print("-" * 80)
    for rel, meta in TARGETS.items():
        full = os.path.join(ROOT, rel)
        actual = count_words(full)
        target = meta["target"]
        total_actual += actual
        total_target += target
        if actual > 0:
            written_actual += actual
            written_target += target
        if only_written and actual == 0:
            continue
        ratio = f"{(actual / target * 100):5.1f}%" if target else "  n/a"
        print(f"{rel:<52} {actual:>8,} {target:>8,} {ratio:>7}")

    print("-" * 80)
    if written_target:
        print(f"{'WRITTEN SECTIONS SUBTOTAL':<52} {written_actual:>8,} {written_target:>8,} {(written_actual/written_target*100):5.1f}%")
    print(f"{'FULL BOOK TOTAL (1651 = 212,331w)':<52} {total_actual:>8,} {total_target:>8,} {(total_actual/total_target*100):5.1f}%")

if __name__ == "__main__":
    main()
