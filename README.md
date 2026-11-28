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

## How to run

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

```bash
python add_ner_column.py train
python add_ner_column.py test
```

This writes `train_parsed_tagged.conllu` with the 4th column holding `POS+TAG`, for example `PROP+B-LOC`.

**Step 4: analyze**

```bash
python analysis.py train
python analysis.py test
```

Prints how many entities are connected and how many failures come from conjunctions. 

This writes two files:

- `failures_train.txt`: every entity that is not connected, with each token shown as `form(id->head relation)`
- `conjunction_train.txt`: the same entities, labeled `CONJ` (connected once the و+/ف+ is dropped) or `OTHER`

## Current results

| | Entities | Connected | Failures | CONJ | OTHER |
|---|---|---|---|---|---|
| Train | 12,534 | 99.0% | 125 | 55 | 70 |
| Test | 3,009 | 98.9% | 34 | 12 | 22 |
