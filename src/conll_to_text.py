from camel_tools.utils.dediac import dediac_ar   # type: ignore # removes Arabic diacritics
from camel_tools.utils.normalize import normalize_unicode  # standard Unicode forms
from camel_tools.utils.charmap import CharMapper           # CAMeL's character cleaning
from camel_tools.tokenizers.word import simple_word_tokenize  # splits off punctuation
import sys

arclean = CharMapper.builtin_mapper("arclean")

# return two parallel lists from the whole corpus (test and train) file:
#   all_words[i] = the words of sentence i
#   all_tags[i]  = the NER tags of sentence i
def read_corpus(file_path):
    with open(file_path, "r", encoding="utf-8") as corpus_file:
        file_content = corpus_file.read()
        sentences = file_content.strip().split("\n\n") #sentence[i] is a block of "WORD TAG" lines.
        all_words = []
        all_tags = []
        for sentence in sentences:
            words = []
            tags = []
            for line in sentence.split("\n"):
                word_tag = line.split()
                words.append(word_tag[0])
                tags.append(word_tag[1])
            all_words.append(words)
            all_tags.append(tags)

    return all_words, all_tags

# split a word exactly like CamelParser's "-f text" mode does
def parser_pieces(word):
    cleaned = normalize_unicode(word) # unify Unicode forms
    cleaned = dediac_ar(cleaned) # remove diacritics
    cleaned = arclean(cleaned) # remove tatweel, map Arabic punctuation
    cleaned = simple_word_tokenize(cleaned)
    return cleaned

# a split word gives its tag to every piece
def expand_tags(words,tags):
    new_tags = []
    for i in range(len(words)):
        pieces = parser_pieces(words[i])
        for piece in range(len(pieces)):
            if piece > 0 and tags[i] != 'O':
                new_tags.append("I-"+tags[i][2:]) # later pieces continue the entity
            else:
                new_tags.append(tags[i])
    return new_tags

if __name__ == "__main__":
    corpus_path = sys.argv[1]   # e.g. corpus/cleananercorp_train.txt
    name = sys.argv[2]          # train or test

    all_words, all_tags = read_corpus(corpus_path)

    with open("outputs/" + name + "_text.txt", "w", encoding="utf-8") as text_file:
        for words in all_words:
            text_file.write(" ".join(words) + "\n")

    with open("outputs/" + name + "_tags.txt", "w", encoding="utf-8") as tags_file:
        for i in range(len(all_words)):
            tags_file.write(" ".join(expand_tags(all_words[i], all_tags[i])) + '\n')