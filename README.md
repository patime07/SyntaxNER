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

## Project layout

```
corpus/     input: CleanANERCorp, one "WORD TAG" per line, an empty line between sentences
src/        the scripts
outputs/    generated text, tags and parses (not in git, recreate with the scripts)
results/    summaries and failure lists, one folder per parser (in git, to track results)
```

## How to run

Run every command from the project root, with the venv active:

```bash
source camel_parser/venv/bin/activate
```

The commands below use the CATiB parser. For UD, replace `catib` with `ud` everywhere.

### Step 1: corpus to text and tags

```bash
python src/conll_to_text.py corpus/cleananercorp_train.txt train
python src/conll_to_text.py corpus/cleananercorp_test.txt test
```

| Input | Output |
| --- | --- |
| `corpus/cleananercorp_train.txt` | `outputs/train_text.txt`: the words, one sentence per line, not cleaned |
| | `outputs/train_tags.txt`: the NER tags, one per token the parser will produce |

The text is not cleaned here: the parser does its standard cleaning itself (`-f text`). When the parser splits a word, for example `(د` into `(` and `د`, the word's tag is given to every piece (`B-ORG`, `I-ORG`), so tags and parser tokens always match.

### Step 2: parse

```bash
cd camel_parser
python text_to_conll_cli.py -f text -b calima-msa-s31 -d bert -m catib -i ../outputs/train_text.txt > ../outputs/catib/train_parsed.conllu
python text_to_conll_cli.py -f text -b calima-msa-s31 -d bert -m catib -i ../outputs/test_text.txt > ../outputs/catib/test_parsed.conllu
cd ..
```

| Input | Output |
| --- | --- |
| `outputs/train_text.txt` | `outputs/catib/train_parsed.conllu`: one dependency tree per sentence |

### Step 3: add the NER tags to the trees

The last argument is the labeling scheme, which decides the tag of a proclitic (a prefix such as و+ or ب+):

- `copy`: every proclitic copies its word's tag, so the و+ in وأوباما is `B-PERS`
- `C`: a conjunction (و+, ف+) on the first word of an entity gets the label `C` and is left out of the entity
- `detach`: any proclitic (و+, ف+, ل+, ب+ ...) on a word that starts an entity gets `O` and is left out of the entity, so only أوباما is `B-PERS`. A proclitic inside an entity keeps the entity's tag, as in صندوق الإيداع والتدبير

```bash
python src/add_ner_column.py catib train copy
python src/add_ner_column.py catib train C
python src/add_ner_column.py catib train detach
python src/add_ner_column.py catib test copy
python src/add_ner_column.py catib test C
python src/add_ner_column.py catib test detach
```

| Input | Output |
| --- | --- |
| `outputs/train_tags.txt` and `outputs/catib/train_parsed.conllu` | `outputs/catib/train_parsed_tagged_<scheme>.conllu` |

The 4th column of the output holds `POS+TAG`, for example `PROP+B-LOC`.

### Step 4: analyze

```bash
python src/analysis.py catib train copy
python src/analysis.py catib train C
python src/analysis.py catib train detach
python src/analysis.py catib test copy
python src/analysis.py catib test C
python src/analysis.py catib test detach
```

To compare with Jie & Lu (2019), analyze the entities longer than 2 words over the whole corpus (train + test):

```bash
python src/analysis.py catib all copy
python src/analysis.py catib all C
python src/analysis.py catib all detach
```

| Input | Output (in `results/catib/`) |
| --- | --- |
| `outputs/catib/train_parsed_tagged_<scheme>.conllu` | `summary_train_<scheme>.txt`: number of entities and % connected |
| | `failures_train_<scheme>.txt`: every entity that is not connected, each token shown as `form(id->head relation)` |
| | `conjunction_train.txt` (copy only): the failures labeled `CONJ` (connected once the و+/ف+ is dropped) or `OTHER` |
| train and test files together (`all`) | `summary_all_<scheme>.txt`: % connected for entities longer than 2 words |

### Tracking results

After a run, commit `results/` with a message saying what changed. `git diff results/` then shows which numbers changed and which entities started or stopped failing.

## Results

These numbers come from the earlier version of the pipeline (dataset-specific cleaning, `-f preprocessed_text`, CATiB parser). They will be updated after the rerun with the standard preprocessing and the `detach` scheme.

Percentage of connected entities. Numbers in parentheses are non-connected entities.

| Scheme                       | Train (12,534)      | Test (3,009)        | All (15,543)        | All, >2 words (1,565) |
| ---------------------------- | ------------------- | ------------------- | ------------------- | --------------------- |
| Copy                         | 99.0 (125)          | 98.9 (34)           | 99.0 (159)          | 97.6                  |
| C, all conjunctions          | 98.8 (153)          | 98.7 (40)           | 98.8 (193)          | 93.6                  |
| **C, first word only** | **99.4** (70) | **99.3** (22) | **99.4** (92) | **98.1**        |

- **Copy:** each conjunction clitic keeps its word's tag.
- **C, all conjunctions:** every و+/ف+ in an entity is labeled `C`. This lowers the results, because removing the conjunction from inside a name splits the entity.
- **C, first word only:** the `C` scheme. It fixes all 55 train and 12 test conjunction failures.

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
