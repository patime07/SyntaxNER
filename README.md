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

Steps 3 and 4 take a second argument, the labeling scheme:

- `copy`: every token copies its word's NER tag, so the و+ in وأوباما is `B-PERS`
- `C`: a و+/ف+ attached to an entity word gets the label `C` and is left out of the entity, so only أوباما is `B-PERS`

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

|       | Entities | Connected | Failures | CONJ | OTHER |
| ----- | -------- | --------- | -------- | ---- | ----- |
| Train | 12,534   | 99.0%     | 125      | 55   | 70    |
| Test  | 3,009    | 98.9%     | 34       | 12   | 22    |

Entities longer than 2 words, whole corpus, compared with Jie & Lu (2019, Table 2):

<<<<<<< HEAD
| Dataset | Connected |
|---|---|
| CleanANERCorp, Arabic (this repo) | 97.6% |
| OntoNotes 5.0, English | 98.5% |
| OntoNotes 5.0, Chinese | 92.9% |
| SemEval 2010, Catalan | 100.0% |
| SemEval 2010, Spanish | 100.0% |
=======
| Dataset                           | Entities | Connected |
| --------------------------------- | -------- | --------- |
| CleanANERCorp, Arabic (this repo) | 1,565    | 97.6%     |
| OntoNotes 5.0, English            |          | 98.5%     |
| OntoNotes 5.0, Chinese            |          | 92.9%     |
| SemEval 2010, Catalan             |          | 100.0%    |
| SemEval 2010, Spanish             |          | 100.0%    |
>>>>>>> c591a74 (updated the code files with C scheme vs copy scheme)
