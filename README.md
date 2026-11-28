# SyntaxNER

Do Arabic named entities form syntactic units?

This project parses the CleanANERCorp NER corpus with CamelParser and checks how often each named entity forms a connected piece of the dependency tree. Connected means exactly one entity token has its head outside the entity. It also finds the entities that break this rule, and tells apart the failures caused by conjunctions (و+, ف+) from all other failures.

## What is in this repo

| File | What it does |
|---|---|
| `corpus/` | CleanANERCorp train and test files (one `word TAG` per line) |
| `cleananercorp_to_text.py` | Step 1: cleans the words and writes the text and tags files |
| `train_parsed.conllu`, `test_parsed.conllu` | Step 2 output: CamelParser trees (included because they need a licensed database to recreate) |
| `add_ner_column.py` | Step 3: adds the NER tag of each word to its parser tokens |
| `analysis.py` | Step 4: counts connected entities and lists the failures |

All other `.txt` and `.conllu` files are created by the scripts.

## Setup

1. Install CamelParser by following the instructions in its repo: https://github.com/CAMeL-Lab/camel_parser
2. Clone it inside this folder, so that you have `camel_parser/` here.
3. Install the morphology database and the BERT model:

   ```bash
   source camel_parser/venv/bin/activate
   camel_data -i morphology-db-msa-s31
   camel_data -i disambig-bert-unfactored-msa
   camel_data -p morphology-db-msa-s31 /path/to/LDC2010L01.tgz
   ```

   The `calima-msa-s31` database needs the LDC2010L01 (SAMA 3.1) license from the LDC. It is not included in this repo.

## How to run

Run every command from this folder, with the venv active. Each step runs once for `train` and once for `test`.

**Step 1: clean the text**

```bash
python cleananercorp_to_text.py corpus/cleananercorp_train.txt train
python cleananercorp_to_text.py corpus/cleananercorp_test.txt test
```

This writes `train_text.txt` and `train_tags.txt` (one sentence per line), and the same for test.

**Step 2: parse** (you can skip this step: the parsed files are already in the repo)

```bash
cd camel_parser
python text_to_conll_cli.py -f preprocessed_text -b calima-msa-s31 -d bert -m catib -i ../train_text.txt > ../train_parsed.conllu
python text_to_conll_cli.py -f preprocessed_text -b calima-msa-s31 -d bert -m catib -i ../test_text.txt > ../test_parsed.conllu
cd ..
```

**Step 3: add the NER tags to the trees**

```bash
python add_ner_column.py train
python add_ner_column.py test
```

This writes `train_parsed_tagged.conllu`. The 4th column now holds `POS+TAG`, for example `PROP+B-LOC`.

**Step 4: analyze**

```bash
python analysis.py train
python analysis.py test
```

This prints how many entities are connected and how many failures come from conjunctions. It also writes two files:

- `failures_train.txt`: every entity that is not connected, with each token shown as `form(id->head relation)`
- `conjunction_train.txt`: the same entities, labeled `CONJ` (connected once the و+/ف+ is dropped) or `OTHER`

## Current results

| | Entities | Connected | 3+ word entities connected | Failures | CONJ | OTHER |
|---|---|---|---|---|---|---|
| Train | 12,534 | 99.0% | 97.8% | 125 | 55 | 70 |
| Test | 3,009 | 98.9% | 96.7% | 34 | 12 | 22 |

## Credits

- CleanANERCorp: AlDuwais, Al-Khalifa and AlSalman (2024), https://github.com/iwan-rg/CLEANANERCorp
- CamelParser: CAMeL Lab, NYU Abu Dhabi, https://github.com/CAMeL-Lab/camel_parser
