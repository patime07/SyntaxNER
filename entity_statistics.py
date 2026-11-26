# I check to which extent NER spans form perfect subtrees and where misalignent happens
# subtree rate = the percentage of entities that form a complete subtree. 
# An entity passes if exactly one of its tokens has its head outside the entity, and no token outside the entity has its head inside it. Report it for all entities and for entities of 3+ words (to compare with Jie & Lu)


# tokens = [
#     {"id": 1, "form": "سافر",      "tag": "O",     "feats": "feat1 | feat2 | token_type=baseword"},
#     {"id": 2, "form": "ل+",        "tag": "B-LOC", "feats": "token_type=prc1"},
#     {"id": 3, "form": "أفغانستان", "tag": "B-LOC", "feats": "token_type=baseword"},
#     {"id": 4, "form": "مع",        "tag": "O",     "feats": "token_type=baseword"},
#     {"id": 5, "form": "+ه",        "tag": "O",     "feats": "token_type=enc0"}]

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

# Return the token_type of a token: baseword, prc2 or enc0
def get_token_type(token):
    for feat in token["feats"].split("|"):
         if feat.startswith("token_type="):
             return feat[len("token_type="):]
    return "baseword"

# Return True if the token is a conjunction like و+ or ف+.
def is_conjunction(token):
    for feat in token["feats"].split("|"):
        if feat == "ud=CCONJ":
            return True
    return False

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


# Find the entities of one sentence, each entity = its type + its words.
def find_entities(tokens):
    words = glue_tokens(tokens) 

#     ... [ {"id": 3, "form": "word", "tag": "I-PERS", ...} ],
#     [ {"id": 4, "form": "و+", "tag": "B-PERS", ...}, {"id": 5, "form": "أوباما", "tag": "B-PERS", ...} ],
#     [ {"id": 6, "form": "في", "tag": "O", ...} ], ...]
    entities = [] 
    previous_tag = "O"
    for word in words:
        tag = word[0]["tag"]
        if tag == "O":
            pass   # not part of any entity
        elif tag.startswith("I-") and previous_tag[2:] == tag[2:]: # I- of the same type as the previous word -> continue that entity
            entities[-1]["words"].append(word) #add the word to the last entity
        else:
            # B- or an I- that doesn't continue anything (annotation error?) -> start a new entity
            entities.append({"type": tag[2:], "words": [word]})
        previous_tag = tag
    return entities # returns a list of dictionnaries with entries "type" and "words"

# scheme = "copy": every token of an entity word belongs to the entity
# scheme = "C":    a conjunction on the FIRST word of an entity is left out
# (e.g. ونايفة -> only نايفه is the entity, و+ is "C")

# List the token ids of one entity.
# scheme = "copy": all tokens of its words
# scheme = "C":    leave out a conjunction on the first word example: و+ in ونايفة
def get_token_ids(entity, scheme):
    token_ids = []
    for word_number in range(len(entity["words"])):
        for token in entity["words"][word_number]:
            if scheme == "C" and word_number == 0 and is_conjunction(token):
                continue
            token_ids.append(token["id"])
    return token_ids

# is the entity connected?
# True if exactly ONE of its tokens has its head outside the entity
# (that token is the entity's head; all the others hang inside it).
def is_connected(tokens, token_ids):
    heads_outside = 0
    for token in tokens:
        if token["id"] in token_ids and token["head"] not in token_ids:
            heads_outside = heads_outside + 1
    return heads_outside == 1


# is the entity a complete subtree?
# Connected, AND no token outside the entity has its head inside it.
def is_complete_subtree(tokens, token_ids):
    if not is_connected(tokens, token_ids):
        return False
    for token in tokens:
        if token["id"] not in token_ids and token["head"] in token_ids:
            return False
    return True

# Count how many entities pass each check, print the rates,
# and save the entities that are NOT connected to a file.
def report(all_sentences, scheme, failures_path):
    total = 0
    connected = 0
    complete = 0
    failures_file = open(failures_path, "w", encoding="utf-8")
    for sentence_number in range(len(all_sentences)):
        tokens = all_sentences[sentence_number]
        for entity in find_entities(tokens):
            token_ids = get_token_ids(entity, scheme)
            total = total + 1
            if is_complete_subtree(tokens, token_ids):
                complete = complete + 1
            if is_connected(tokens, token_ids):
                connected = connected + 1
            else:
                # Write each token of the failing entity as: form(id->head relation)
                parts = []
                for token in tokens:
                    if token["id"] in token_ids:
                        parts.append(token["form"] + "(" + str(token["id"]) + "->"
                                     + str(token["head"]) + " " + token["relation"] + ")")
                failures_file.write("sentence " + str(sentence_number + 1) + " | "
                                    + entity["type"] + " | " + " ".join(parts) + "\n")
    failures_file.close()

    print("Scheme:", scheme, "| entities:", total)
    print("  connected:        ", connected, "=", round(100 * connected / total, 1), "%")
    print("  complete subtree: ", complete, "=", round(100 * complete / total, 1), "%")


all_sentences = read_tagged_sentences("test_parsed_tagged.conllu")
report(all_sentences, "copy", "failures_copy.txt")
report(all_sentences, "C", "failures_C.txt")