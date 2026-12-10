import sys

# Read the tags file: one line per sentence, tags separated by spaces
def read_tags(tags_path):
    all_tags = []
    with open(tags_path, "r", encoding="utf-8") as tags_file:
        for line in tags_file:
            all_tags.append(line.split())
    return all_tags

def read_conll_sentences(conll_path):
    with open(conll_path, "r", encoding="utf-8") as conll_file:
        file_content = conll_file.read()
    return file_content.strip().split("\n\n")

def get_token_type(columns):
    feats = columns[5]
    for feat in feats.split("|"):
        if feat.startswith("token_type="):
            return feat[len("token_type="):]
    return "baseword"   # no token_type -> treat it as a normal word


# does word number i start an entity?
# yes for B-, and for an I- that doesn't continue the previous word (annotation error)
def starts_entity(tags, i):
    tag = tags[i]
    if tag.startswith("B-"):
        return True
    if tag.startswith("I-"):
        if i == 0:
            return True                         # I- at the start of the sentence
        return tags[i - 1][2:] != tag[2:]       # previous word is O or another type
    return False


# NER tag of its word at the end of every token row of one sentence.
# A proclitic (و+ ف+ ل+ ب+ ...) on a word that starts an entity is detached: it gets O.
# Inside an entity it keeps the entity's tag (صندوق الإيداع والتدبير).
def tag_sentence(sentence_block, tags):

    output_lines = []
    word_number = -1   # index of the last baseword we have seen

    for line in sentence_block.split("\n"):

        if line.startswith("#"): #text = ... (first line)
            output_lines.append(line)
            continue

        columns = line.split("\t")
        token_type = get_token_type(columns)

        if token_type == "baseword":
            word_number = word_number + 1
            tag = tags[word_number]
        elif token_type == "enc0":
            tag = tags[word_number]          # suffix - belongs to the previous word
        else:
            tag = tags[word_number + 1]      # prefix - belongs to the next word
            # a proclitic on a word that starts an entity is detached -> O
            if starts_entity(tags, word_number + 1):
                tag = "O"
        columns[3] = columns[3] + "+" + tag   
        output_lines.append("\t".join(columns))

    return "\n".join(output_lines)


if __name__ == "__main__":
    parser = sys.argv[1] # catib or ud
    name = sys.argv[2] # train or test
    folder = "outputs/" + parser + "/"

    all_tags = read_tags("outputs/" + name + "_tags.txt")
    sentence_blocks = read_conll_sentences(folder + name + "_parsed.conllu")

    with open(folder + name + "_parsed_tagged.conllu", "w", encoding="utf-8") as output_file:
        for i in range(len(sentence_blocks)):
            output_file.write(tag_sentence(sentence_blocks[i], all_tags[i]) + "\n\n")