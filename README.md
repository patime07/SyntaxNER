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

Each token gets the NER tag of its word, with one rule for proclitics (prefixes such as و+, ف+, ل+, ب+): a proclitic on a word that starts an entity is detached and gets `O`, so in وأوباما only أوباما is `B-PERS`. A proclitic inside an entity keeps the entity's tag, as in صندوق الإيداع والتدبير.

```bash
python src/add_ner_column.py catib train
python src/add_ner_column.py catib test
```

| Input | Output |
| --- | --- |
| `outputs/train_tags.txt` and `outputs/catib/train_parsed.conllu` | `outputs/catib/train_parsed_tagged.conllu` |

The 4th column of the output holds `POS+TAG`, for example `PROP+B-LOC`.

### Step 4: analyze

```bash
python src/analysis.py catib train
python src/analysis.py catib test
```

To compare with Jie & Lu (2019), analyze the entities longer than 2 words over the whole corpus (train + test):

```bash
python src/analysis.py catib all
```

| Input | Output (in `results/catib/`) |
| --- | --- |
| `outputs/catib/train_parsed_tagged.conllu` | `summary_train.txt`: number of entities and % connected |
| | `failures_train.txt`: every entity that is not connected, each token shown as `form(id->head relation)` |
| train and test files together (`all`) | `summary_all.txt`: % connected for entities longer than 2 words |

### Tracking results

After a run, commit `results/` with a message saying what changed. `git diff results/` then shows which numbers changed and which entities started or stopped failing.

## Results

Percentage of connected entities, CATiB parser. Numbers in parentheses are non-connected entities.

| Train (12,531) | Test (3,007) | All, >2 words (1,579) |
| -------------- | ------------ | --------------------- |
| 99.4 (77)      | 99.2 (25)    | 98.1 (30)             |

Entities longer than 2 words (whole corpus = train + test) compared with Jie & Lu (2019, Table 2):

| Dataset                              | Connected |
| ------------------------------------ | --------- |
| CleanANERCorp, Arabic (this repo)    | 98.1%     |
| OntoNotes 5.0, English               | 98.5%     |
| OntoNotes 5.0, Chinese                               | 92.9%     |
| SemEval 2010, Catalan                                | 100.0%    |
| SemEval 2010, Spanish                                | 100.0%    |
