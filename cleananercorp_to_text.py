from camel_tools.utils.dediac import dediac_ar   # type: ignore # removes Arabic diacritics

# return two parallel lists from the test file:
#   all_words[i] = the words of sentence i
#   all_tags[i]  = the NER tags of sentence i
def read_testfile():
    with open("corpus/cleananercorp_test.txt", "r", encoding="utf-8") as test_file:
        file_content = test_file.read()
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

def clean_word(word):
    # Clean the word itself -> every word still matches its NER tag.
    cleaned = dediac_ar(word)            # remove diacritics
    cleaned = cleaned.replace("ـ", "")   # remove tatweel
    cleaned = cleaned.replace("؛", "")   # remove Arabic semicolon
    cleaned = cleaned.replace("–", "")   # remove en dash
    # to not create an empty word.
    if cleaned == "":
        cleaned = word
    return cleaned

def clean_sentences(all_words):
    cleaned_sentences = []
    for words in all_words:
        cleaned_words = []
        for word in words:
            cleaned_words.append(clean_word(word))
        cleaned_sentences.append(cleaned_words)
    return cleaned_sentences

all_words, all_tags = read_testfile()
all_words = clean_sentences(all_words)

# One cleaned sentence per line -> input for the parser
with open("test_text.txt", "w", encoding="utf-8") as text_file:
    for words in all_words:
        text_file.write(" ".join(words) + "\n")


# One line of tags per sentence, same order as test_text.txt
with open("test_tags.txt", "w", encoding="utf-8") as tags_file:
    for tags in all_tags:
        tags_file.write(" ".join(tags) + "\n")