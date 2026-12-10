import sys 

# I check to which extent NER spans form perfect subtrees and where misalignent happens
def read_tagged_sentences(conll_path):
    with open(conll_path, "r", encoding="utf-8") as conll_file:
        file_content = conll_file.read()

    all_sentences = []
    # go over once block/sentence at a time
    for sentence_block in file_content.strip().split("\n\n"):
        tokens = []
        for line in sentence_block.split("\n"):
            # Skip the first # text = ... line then the second # treeTokens = ... line
            if line.startswith("#"):
                continue
            columns = line.split("\t")
            pos_and_tag = columns[3].split("+") # 4th column is "POS+TAG" 

            token = {
                "id": int(columns[0]),      # position in the sentence, starts at 1
                "form": columns[1],         # the token, e.g. "و+"
                "pos": pos_and_tag[0],      # e.g. "PROP"
                "tag": pos_and_tag[1],      # e.g. "B-LOC"
                "head": int(columns[6]),    # id of the parent token (0 = root)
                "relation": columns[7],     # e.g. "MOD", "IDF"
                "feats": columns[5],        # will be used later to find the conjunctions
            }
            tokens.append(token)
        all_sentences.append(tokens)
    return all_sentences
# tokens = [
# {"id": 3, "form": "أفغانستان", "pos": "PROP", "tag": "B-LOC", "head": 2, "relation": "OBJ", "feats": "...|token_type=baseword"}


# Return the token_type of a token: baseword, prc2 or enc0
def get_token_type(token):
    for feat in token["feats"].split("|"):
         if feat.startswith("token_type="):
             return feat[len("token_type="):]
    return "baseword"

# Return the NER tag of a word from its baseword (not C)
def get_word_tag(word):
    for token in word:
        if get_token_type(token) == "baseword":
            return token["tag"]

# stick the parser's tokens back to the original words
def glue_tokens(tokens):
    words = []
    prefixes = []   # prefixes (و+, ب+) whose baseword hasn't come yet
    for token in tokens:
        token_type = get_token_type(token)
        if token_type == "baseword":
            # A word = the waiting prefixes + this baseword
            words.append(prefixes + [token]) # [ل+, أفغانستان] !!! word[0] = ل+
            prefixes = []
        elif token_type == "enc0":
            words[-1].append(token)   # join the suffix to the previous word
        else:
            prefixes.append(token)   # we store the prefix to wait for the next baseword
    return words

# Find the entities of a single sentence
def find_entities(tokens):
    words = glue_tokens(tokens) 
#     ... [ {"id": 3, "form": "word", "tag": "I-PERS", ...} ],
#     [ {"id": 4, "form": "و+", "tag": "B-PERS", ...}, {"id": 5, "form": "أوباما", "tag": "B-PERS", ...} ],
#     [ {"id": 6, "form": "في", "tag": "O", ...} ], ...]
    entities = [] 
    previous_tag = "O"
    for word in words:
        tag = get_word_tag(word) #it accounts for the "C" label
        if tag == "O":
            pass   # not part of any entity
        elif tag.startswith("I-") and previous_tag[2:] == tag[2:]: # I- of the same type as the previous word -> continue that entity
            entities[-1]["words"].append(word) #add the word to the last entity
        else:
            # B- or an I- that doesn't continue anything (annotation error?) -> start a new entity
            entities.append({"type": tag[2:], "words": [word]})
        previous_tag = tag
    return entities 

# List the token ids of one entity.
def get_token_ids(entity): #will take one dictionnary from the find_entities(tokens) return
    token_ids = []
    for word in entity["words"]:
        for token in word:
            if token["tag"] == "C" or token["tag"] == "O":
                continue # skip the "C" entities as they are not part of the entity or detached proclitics are not part of the entity
            token_ids.append(token["id"])
    return token_ids

# is the entity connected?
# entity has ONE head and all other entities hang inside it
def is_connected(tokens, token_ids):
    heads_outside = 0
    for token in tokens:
        if token["id"] in token_ids and token["head"] not in token_ids:
            heads_outside = heads_outside + 1
    return heads_outside == 1 #True if exactly one head outisde the entity
    
# after manual inspection, conjunctions seem to be contributing to most mismatches so we investigate the number of instances where conjunction is a problem
def is_conjunction(token):
    # UD parser output: the POS is "CCONJ"
    if token["pos"] == "CCONJ":
        return True
    # CATiB parser output: the feats have "ud=CCONJ"
    for feat in token["feats"].split("|"):
        if feat == "ud=CCONJ":
            return True
    return False

# Connected % for entities longer than 2 words (to compare with Jie & Lu paper)
def long_entities_analysis(all_sentences):
    total = 0
    connected = 0
    for tokens in all_sentences:
        for entity in find_entities(tokens):
            if len(entity["words"]) <= 2:
                continue   # keep only entities of 3+ words
            total = total + 1
            if is_connected(tokens, get_token_ids(entity)):
                connected = connected + 1
    return f"entities longer than 2 words: {total} | connected: {connected} = {round(100 * connected / total, 1)} %"

# count how many entities pass each check, print the rates + 
# save the entities that are NOT connected to file.
def analysis(all_sentences, output_path):
    total = 0
    connected = 0
    failures_file = open(output_path, "w", encoding="utf-8")
    for sentence_number in range(len(all_sentences)):
        tokens = all_sentences[sentence_number]
        for entity in find_entities(tokens):
            token_ids = get_token_ids(entity)
            total = total + 1
            if is_connected(tokens, token_ids):
                connected = connected + 1
            else:
                # failing example 
                parts = []
                for token in tokens:
                    if token["id"] in token_ids:
                        # e.g. أوباما(5->4 OBJ)
                        parts.append(f"{token['form']}({token['id']}->{token['head']} {token['relation']})")
                failures_file.write(f"sentence {sentence_number + 1} | {entity['type']} | {' '.join(parts)}\n")
    failures_file.close()
    return f"{total} entities | connected: {connected} = {round(100 * connected / total, 1)} %"

# failed cases = conjunction failures CONJ vs OTHER
def conjunction_analysis(all_sentences, output_path):
    conj = 0
    other = 0
    with open(output_path, "w", encoding="utf-8") as output_file:
        for sentence_number in range(len(all_sentences)):
            tokens = all_sentences[sentence_number]
            for entity in find_entities(tokens):
                token_ids = get_token_ids(entity)
                if is_connected(tokens, token_ids):
                    continue   # it is not a failure
                first_token = entity["words"][0][0]
                # CONJ, once dropped forms a connected subtree
                if is_conjunction(first_token) and is_connected(tokens, token_ids[1:]):
                    label = "CONJ"
                    conj = conj + 1
                else:
                    label = "OTHER"
                    other = other + 1
                # the entity's tokens for instance: "و+ أميركا"
                forms = []
                for word in entity["words"]:
                    for token in word:
                        forms.append(token["form"])
                output_file.write(f"{label}\tsentence {sentence_number + 1}\t{entity['type']}\t{' '.join(forms)}\n")
        return f"CONJ: {conj} vs OTHER: {other} | CONJ = {round(100 * conj / (conj + other), 1)} %"


if __name__ == "__main__":
    parser = sys.argv[1]   # catib or ud
    name = sys.argv[2]     # train, test or all
    scheme = sys.argv[3]   # copy or C
    inputs = "outputs/" + parser + "/"
    results = "results/" + parser + "/"

    summary_lines = []   # saves teh results for a run

    if name == "all":
        all_sentences = read_tagged_sentences(inputs + "train_parsed_tagged_" + scheme + ".conllu") + read_tagged_sentences(inputs + "test_parsed_tagged_" + scheme + ".conllu")
        summary_lines.append(long_entities_analysis(all_sentences))
    else:
        sentences = read_tagged_sentences(inputs + name + "_parsed_tagged_" + scheme + ".conllu")
        summary_lines.append(analysis(sentences, results + "failures_" + name + "_" + scheme + ".txt"))
        if scheme == "copy":
            summary_lines.append(conjunction_analysis(sentences, results + "conjunction_" + name + ".txt"))

    with open(results + "summary_" + name + "_" + scheme + ".txt", "w", encoding="utf-8") as summary_file:
        for line in summary_lines:
            print(line)
            summary_file.write(line + "\n")
