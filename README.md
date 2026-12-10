# SyntaxNER

## Setup

1. Install CamelParser: https://github.com/CAMeL-Lab/camel_parser
2. Clone it inside this folder to get `camel_parser/` here
3. Install the morphology database and the BERT model:

   ```bash
   source camel_parser/venv/bin/activate
   camel_data -i morphology-db-msa-s31
   camel_data -i disambig-bert-unfactored-msa
   camel_data -p morphology-db-msa-s31 /path/to/LDC2010L01.tgz
   ```

## Run everything (recommended)

All settings are in `config.yaml`: the parser model (`catib` or `ud`), the corpus files, and the labeling schemes. Change a value, then run:

```bash
source camel_parser/venv/bin/activate
python run_pipeline.py
```

This runs steps 1 to 4 below for train and test and for every scheme. Outputs go to `results/<parser model>/` (e.g. `results/ud/`), so runs with different parsers never overwrite each other. The printed results, with the date and the settings used, are saved in `results/<parser model>/summary.txt`.

Parsing is slow, so an existing `<split>_parsed.conllu` in the output folder is reused. Set `reparse: true` in `config.yaml` to parse again.

## How to run step by step

Each command step runs once for `train` and once for `test`.

**Step 1: clean the text**

```bash
python cleananercorp_to_text.py corpus/cleananercorp_train.txt train
python cleananercorp_to_text.py corpus/cleananercorp_test.txt test
```

This writes `train_text.txt` and `train_tags.txt`

**Step 2: parse**

```bash
cd camel_parser
python text_to_conll_cli.py -f preprocessed_text -b calima-msa-s31 -d bert -m catib -i ../train_text.txt > ../train_parsed.conllu
python text_to_conll_cli.py -f preprocessed_text -b calima-msa-s31 -d bert -m catib -i ../test_text.txt > ../test_parsed.conllu
cd ..
```

This writes `train_parsed.conllu` and `test_parsed.conllu`

**Step 3: add the NER tags to the trees**

Steps 3 and 4 take a second argument, the labeling scheme:

- `copy`: every token copies its word's NER tag, so the و+ in وأوباما is `B-PERS`
- `C`: a و+/ف+ on the first word of an entity gets the label `C` and is left out of the entity, so only أوباما is `B-PERS`. A conjunction inside an entity stays part of it.

```bash
python add_ner_column.py train copy
python add_ner_column.py train C
python add_ner_column.py test copy
python add_ner_column.py test C
```

This writes `train_parsed_tagged_copy.conllu` and `train_parsed_tagged_C.conllu` (and the same for test). The 4th column holds `POS+TAG`, for example `PROP+B-LOC`, or `PRT+C` for a conjunction under the C scheme.

**Step 4: analyze**

```bash
python analysis.py train copy
python analysis.py train C
python analysis.py test copy
python analysis.py test C
```

Prints how many entities are connected. It writes:

- `failures_train_copy.txt` (or `_C`): every entity that is not connected, with each token shown as `form(id->head relation)`
- `conjunction_train.txt` (copy scheme only): the same entities, labeled `CONJ` (connected once the و+/ف+ is dropped) or `OTHER`

To compare with Jie & Lu (2019), run the analysis on entities longer than 2 words over the whole corpus (train + test):

```bash
python analysis.py all copy
python analysis.py all C
```

## Current results

Percentage of connected entities under each conjunction scheme. Numbers in parentheses are non-connected entities.

| Scheme                       | Train (12,534)      | Test (3,009)        | All (15,543)        | All, >2 words (1,565) |
| ---------------------------- | ------------------- | ------------------- | ------------------- | --------------------- |
| Copy                         | 99.0 (125)          | 98.9 (34)           | 99.0 (159)          | 97.6                  |
| C, all conjunctions          | 98.8 (153)          | 98.7 (40)           | 98.8 (193)          | 93.6                  |
| **C, first word only** | **99.4** (70) | **99.3** (22) | **99.4** (92) | **98.1**        |

- **Copy:** each conjunction clitic keeps its word's tag.
- **C, all conjunctions:** every و+/ف+ in an entity is labeled `C`. This lowers the results, because removing the conjunction from inside a name splits the entity.
- **C, first word only:** the scheme used by `add_ner_column.py` (`C` argument). It fixes all 55 train and 12 test conjunction failures.

Under copy, 55 of the 125 train failures (44%) and 12 of the 34 test failures (35%) come from conjunctions (`conjunction_*.txt`).

Entities longer than 2 words (whole corpus = train + test) compared with Jie & Lu (2019, Table 2):

| Dataset                                              | Connected |
| ---------------------------------------------------- | --------- |
| CleanANERCorp, Arabic, C first word only (this repo) | 98.1%     |
| CleanANERCorp, Arabic, copy (this repo)              | 97.6%     |
| OntoNotes 5.0, English                               | 98.5%     |
| OntoNotes 5.0, Chinese                               | 92.9%     |
| SemEval 2010, Catalan                                | 100.0%    |
| SemEval 2010, Spanish                                | 100.0%    |
