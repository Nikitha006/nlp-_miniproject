import os
import json
import spacy
import random
import re
from keyword_extractor import KeywordExtractor


class QuestionGenerator:
    def __init__(self):
        """Initialize the question generator."""

        try:
            self.nlp = spacy.load("en_core_web_sm")
            self.spacy_available = True
            print("spaCy model loaded successfully.")
        except Exception:
            print("spaCy not available.")
            self.spacy_available = False
            self.nlp = None

        self.keyword_extractor = KeywordExtractor()

    def _split_sentences(self, text):
        """Split text into sentences."""

        if self.spacy_available:
            doc = self.nlp(text)
            return [
                sent.text.strip()
                for sent in doc.sents
                if len(sent.text.strip()) > 10
            ]

        sentences = re.split(r'[.!?]+', text)

        return [
            s.strip()
            for s in sentences
            if len(s.strip()) > 10
        ]

    def generate_questions(self, text, num_questions=10):
        """
        Generate quiz questions.
        """

        keywords = self.keyword_extractor.extract_keywords(text)

        important_sentences = self.keyword_extractor.get_important_sentences(
            text,
            keywords
        )

        all_sentences = self._split_sentences(text)

        sentence_pool = [
            s for s in important_sentences
            if s in all_sentences
        ]

        if not sentence_pool:
            sentence_pool = all_sentences

        sentence_pool = list(dict.fromkeys(sentence_pool))

        questions = []

        question_types = [
            'mcq',
            'true_false',
            'fill_blank'
        ]

        used_questions = set()

        for i, sentence in enumerate(sentence_pool):

            if len(questions) >= num_questions:
                break

            q_type = question_types[i % len(question_types)]

            question = self._generate_question(
                sentence,
                q_type,
                keywords
            )

            if question and question['question'] not in used_questions:

                questions.append(question)

                used_questions.add(question['question'])

        random.shuffle(questions)

        self._assign_difficulty_levels(questions)

        return questions[:num_questions]

    def _generate_question(self, sentence, q_type, keywords):

        if self.spacy_available:

            doc = self.nlp(sentence)

            if q_type == 'mcq':
                return self._generate_mcq(sentence, doc, keywords)

            elif q_type == 'true_false':
                return self._generate_true_false(sentence, doc)

            elif q_type == 'fill_blank':
                return self._generate_fill_blank(sentence, doc, keywords)

        else:

            if q_type == 'mcq':
                return self._generate_mcq_basic(sentence, keywords)

            elif q_type == 'true_false':
                return self._generate_true_false_basic(sentence)

            elif q_type == 'fill_blank':
                return self._generate_fill_blank_basic(sentence, keywords)

    def _generate_mcq(self, sentence, doc, keywords):
        """Generate MCQ."""

        try:

            nouns = [
                token.text
                for token in doc
                if token.pos_ in ['NOUN', 'PROPN']
                and not token.is_stop
                and len(token.text) > 2
            ]

            nouns = list(dict.fromkeys(nouns))

            if len(nouns) < 1:
                return self._generate_mcq_basic(sentence, keywords)

            correct_answer = nouns[0]

            question_text = (
                f"What is related to '{correct_answer}' "
                f"in the following statement?"
            )

            distractors = self._generate_smart_distractors(
                correct_answer,
                doc
            )

            options = [correct_answer] + distractors

            options = list(dict.fromkeys(options))

            while len(options) < 4:
                options.append(f"Choice {len(options)+1}")

            options = options[:4]

            random.shuffle(options)

            correct_answer_text = correct_answer

            return {
                'type': 'mcq',
                'question': question_text,
                'options': options,
                'correct_answer': correct_answer_text,
                'explanation': (
                    f"The correct answer is '{correct_answer}' "
                    f"based on the original sentence."
                )
            }

        except Exception as e:
            print("MCQ Error:", e)
            return self._generate_mcq_basic(sentence, keywords)

    def _generate_true_false(self, sentence, doc):
        """Generate True/False."""

        try:

            true_statement = sentence

            false_statement = self._create_false_statement(
                sentence,
                doc
            )

            is_true = random.choice([True, False])

            statement = (
                true_statement
                if is_true
                else false_statement
            )

            question_text = f"True or False: {statement}"

            return {
                'type': 'true_false',
                'question': question_text,
                'correct_answer': is_true,
                'explanation': (
                    f"This statement is "
                    f"{'true' if is_true else 'false'} "
                    f"according to the notes."
                )
            }

        except Exception as e:
            print("TF Error:", e)
            return self._generate_true_false_basic(sentence)

    def _generate_fill_blank(self, sentence, doc, keywords):
        """Generate Fill in the Blank."""

        try:

            nouns = [
                token.text
                for token in doc
                if token.pos_ in ['NOUN', 'PROPN']
                and not token.is_stop
                and len(token.text) > 2
            ]

            nouns = list(dict.fromkeys(nouns))

            if not nouns:
                return self._generate_fill_blank_basic(
                    sentence,
                    keywords
                )

            blank_word = random.choice(nouns)

            question_text = re.sub(
                r'\b' + re.escape(blank_word) + r'\b',
                '_____',
                sentence,
                count=1
            )

            return {
                'type': 'fill_blank',
                'question': question_text,
                'correct_answer': blank_word,
                'explanation': (
                    f"The missing word is '{blank_word}'."
                )
            }

        except Exception as e:
            print("Fill Blank Error:", e)
            return self._generate_fill_blank_basic(
                sentence,
                keywords
            )

    def _generate_smart_distractors(
        self,
        correct_answer,
        doc,
        num_distractors=3
    ):
        """Generate better distractors."""

        distractors = []

        nouns = [
            token.text
            for token in doc
            if token.pos_ in ['NOUN', 'PROPN']
            and token.text.lower() != correct_answer.lower()
            and len(token.text) > 2
        ]

        nouns = list(dict.fromkeys(nouns))

        random.shuffle(nouns)

        distractors.extend(nouns[:num_distractors])

        while len(distractors) < num_distractors:
            distractors.append(
                f"Choice {len(distractors)+1}"
            )

        return distractors[:num_distractors]

    def _create_false_statement(self, sentence, doc):
        """Create cleaner false statement."""

        replacements = {
            "supports": "does not support",
            "uses": "does not use",
            "includes": "does not include",
            "contains": "does not contain",
            "enables": "disables",
            "allows": "prevents",
            "is": "is not",
            "are": "are not",
            "was": "was not",
            "can": "cannot",
            "will": "will not"
        }

        words = sentence.split()

        for i, word in enumerate(words):

            clean_word = word.lower().strip(".,!?")

            if clean_word in replacements:

                words[i] = replacements[clean_word]

                return " ".join(words)

        return "It is false that " + sentence

    def _assign_difficulty_levels(self, questions):
        """Assign difficulty."""

        for question in questions:

            length = len(question['question'])

            if question['type'] == 'fill_blank' or length < 50:
                difficulty = 'easy'

            elif length < 100:
                difficulty = 'medium'

            else:
                difficulty = 'hard'

            question['difficulty'] = difficulty

    def _generate_mcq_basic(self, sentence, keywords):

        words = sentence.split()

        if len(words) < 5:
            return None

        correct_answer = words[0]

        question_text = (
            f"What is the correct term from the sentence?"
        )

        distractors = self._generate_distractors_basic(
            correct_answer,
            keywords
        )

        options = [correct_answer] + distractors

        options = list(dict.fromkeys(options))

        while len(options) < 4:
            options.append(f"Choice {len(options)+1}")

        options = options[:4]

        random.shuffle(options)

        return {
            'type': 'mcq',
            'question': question_text,
            'options': options,
            'correct_answer': correct_answer,
            'explanation': (
                f"The answer is '{correct_answer}'."
            )
        }

    def _generate_true_false_basic(self, sentence):

        words = sentence.split()

        if len(words) > 2:
            false_statement = sentence.replace(
                words[1],
                "not " + words[1],
                1
            )
        else:
            false_statement = sentence + " not"

        is_true = random.choice([True, False])

        statement = (
            sentence if is_true
            else false_statement
        )

        return {
            'type': 'true_false',
            'question': f"True or False: {statement}",
            'correct_answer': is_true,
            'explanation': (
                f"This statement is "
                f"{'true' if is_true else 'false'}."
            )
        }

    def _generate_fill_blank_basic(
        self,
        sentence,
        keywords
    ):

        words = sentence.split()

        if len(words) < 3:
            return None

        blank_index = random.randint(
            1,
            len(words) - 2
        )

        blank_word = words[blank_index]

        words[blank_index] = "_____"

        question_text = " ".join(words)

        return {
            'type': 'fill_blank',
            'question': question_text,
            'correct_answer': blank_word,
            'explanation': (
                f"The missing word is '{blank_word}'."
            )
        }

    def _generate_distractors_basic(
        self,
        correct_answer,
        keywords,
        num_distractors=3
    ):

        distractors = []

        keyword_texts = [
            kw for kw, _
            in keywords
            if kw.lower() != correct_answer.lower()
        ]

        random.shuffle(keyword_texts)

        distractors.extend(
            keyword_texts[:num_distractors]
        )

        while len(distractors) < num_distractors:
            distractors.append(
                f"Choice {len(distractors)+1}"
            )

        return distractors[:num_distractors]
