/**
 * The exam pack format, version 1. A pack is one plain JSON file.
 * The full reference with examples lives in docs/pack-format.md.
 */

export type Calculator = 'none' | 'basic' | 'scientific' | 'graphing';

export interface Author {
  name: string;
  url?: string;
}

export interface Pack {
  schema: 'exam-pack/1';
  /** Unique, lowercase, dot or dash separated. Example: "community.calculus.limits-1" */
  id: string;
  title: string;
  subject: string;
  level: string;
  /** BCP 47 language tag, e.g. "en", "es", "pt-BR" */
  language: string;
  version: string;
  authors: Author[];
  /** SPDX licence id. Community packs use CC-BY-SA-4.0 by default. */
  license: string;
  description?: string;
  /**
   * Where the pack sits in the library: a curriculum or exam it is written
   * for ("AP", "IB Diploma", "GRE"...), and the stage of education.
   * Names are used descriptively only; packs are never official material.
   */
  curriculum?: string;
  stage?: Stage;
  /** The public syllabus the questions follow, and when it was last checked. */
  syllabus?: Syllabus;
  /** Markdown shown on the start screen. */
  instructions?: string;
  tags?: string[];
  stimuli?: Stimulus[];
  sections: Section[];
}

export type Stage = 'secondary' | 'admissions' | 'university' | 'graduate';

export interface Syllabus {
  /** The organisation that publishes the syllabus or runs the exam, e.g. "College Board". */
  body: string;
  /** The document's name, e.g. "AP Calculus AB and BC Course and Exam Description". */
  name: string;
  /** Its version or effective year, as the publisher states it. */
  version?: string;
  url?: string;
  /** ISO date the pack was last checked against it. */
  checked: string;
}

export interface Stimulus {
  id: string;
  title?: string;
  /** Markdown. Supports $inline$ and $$display$$ maths. */
  body: string;
}

export interface Section {
  id: string;
  title: string;
  minutes: number;
  calculator: Calculator;
  instructions?: string;
  /** Markdown reference sheet (formulas, constants) available during the section. */
  reference?: string;
  questions: Question[];
}

interface QuestionBase {
  id: string;
  /** Markdown */
  prompt: string;
  /** Id of a stimulus shown beside the question in split view. */
  stimulus?: string;
  points: number;
  /** Markdown shown with the mark scheme after the exam. */
  explanation?: string;
}

export interface ChoiceOption {
  id: string;
  text: string;
}

export interface ChoiceQuestion extends QuestionBase {
  type: 'choice';
  options: ChoiceOption[];
  /** Ids of the correct options. More than one requires `multiple: true`. */
  answer: string[];
  multiple?: boolean;
}

export interface NumericQuestion extends QuestionBase {
  type: 'numeric';
  answer: number;
  /** Absolute tolerance. Default 0. */
  tolerance?: number;
  unit?: string;
}

export interface TextQuestion extends QuestionBase {
  type: 'text';
  accept: string[];
  caseSensitive?: boolean;
}

export interface MathQuestion extends QuestionBase {
  type: 'math';
  /** Accepted answers as LaTeX. Equivalent expressions are accepted too. */
  accept: string[];
  /** Variables the expression may use (default ["x"]). */
  variables?: string[];
}

export interface RubricLevel {
  points: number;
  descriptor: string;
}

export interface RubricCriterion {
  id: string;
  title: string;
  levels: RubricLevel[];
}

export interface LongQuestion extends QuestionBase {
  type: 'long';
  rubric: RubricCriterion[];
  modelAnswer?: string;
  wordLimit?: number;
  /** Proofs and worked solutions: students can insert equations and see them typeset. */
  math?: boolean;
}

export interface CodeTest {
  name: string;
  /** Python run after the student's code. Fails if it raises. */
  code: string;
  /** Hidden tests are not shown to the student before submitting. */
  hidden?: boolean;
}

export interface CodeQuestion extends QuestionBase {
  type: 'code';
  language: 'python';
  starter?: string;
  tests: CodeTest[];
  /** A reference solution: shown after the exam, and run against every test in CI. */
  solution?: string;
  rubric?: RubricCriterion[];
}

export type Question =
  | ChoiceQuestion
  | NumericQuestion
  | TextQuestion
  | MathQuestion
  | LongQuestion
  | CodeQuestion;

export type QuestionType = Question['type'];

/* ---------- Attempts, assignments and results ---------- */

export type Response =
  | { kind: 'choice'; selected: string[] }
  | { kind: 'numeric'; value: string }
  | { kind: 'text'; value: string }
  | { kind: 'math'; latex: string }
  | { kind: 'long'; value: string }
  | { kind: 'code'; source: string; tests?: CodeTestResult[] };

export interface CodeTestResult {
  name: string;
  passed: boolean;
  message?: string;
}

export type LogType =
  | 'start'
  | 'visit'
  | 'answer'
  | 'clear'
  | 'flag'
  | 'unflag'
  | 'section-start'
  | 'section-end'
  | 'pause'
  | 'resume'
  | 'break-start'
  | 'break-end'
  | 'check'
  | 'submit';

export interface LogEvent {
  /** Exam clock: ms of active time since the attempt started. */
  t: number;
  /** Wall-clock time, epoch ms. */
  at: number;
  type: LogType;
  q?: string;
  section?: string;
  detail?: string;
}

export interface Mark {
  points: number;
  /** criterion id -> points awarded */
  criteria?: Record<string, number>;
  comment?: string;
  by: 'auto' | 'self' | 'teacher';
}

export interface SectionState {
  id: string;
  remainingMs: number;
  endedBy?: 'timer' | 'student';
}

export interface AssignmentMeta {
  id: string;
  className: string;
  teacher: string;
  dueAt?: string;
  showResults: 'immediately' | 'after-marking';
}

/**
 * How the student chose to sit this attempt. Recorded on the result so a
 * teacher always sees the conditions (extra time, breaks, practice mode).
 */
export interface AttemptSettings {
  /** 'exam': timed, answers hidden until the end. 'practice': untimed, check each answer as you go. */
  mode: 'exam' | 'practice';
  /** Multiplies every section's time: 1, 1.25, 1.5 or 2. */
  timeMultiplier: number;
  /** Pause the clock for a break at any time. */
  breaks: boolean;
}

export interface Attempt {
  id: string;
  /** Missing on attempts saved before accommodations existed: read as a standard timed exam. */
  settings?: AttemptSettings;
  /** Set while the student is on a break; the exam clock does not run. Epoch ms. */
  breakSince?: number;
  /** Total break time, ms. */
  breakMs?: number;
  /** Between sections: the next section's clock starts when the student continues. */
  between?: boolean;
  /** Practice mode: questions whose answer has been checked (and is now locked). */
  checked?: Record<string, boolean>;
  /** One scratch notepad for the whole attempt. */
  notes?: string;
  pack: Pack;
  studentName: string;
  assignment?: AssignmentMeta;
  startedAt: number;
  submittedAt?: number;
  status: 'in-progress' | 'submitted';
  sectionIndex: number;
  sections: SectionState[];
  current: string;
  responses: Record<string, Response>;
  flags: Record<string, boolean>;
  eliminated: Record<string, string[]>;
  /** container key -> [start, end] text offsets */
  highlights: Record<string, [number, number][]>;
  timeMs: Record<string, number>;
  clockMs: number;
  log: LogEvent[];
  marks: Record<string, Mark>;
}

export interface Assignment {
  schema: 'exam-assignment/1';
  meta: AssignmentMeta;
  pack: Pack;
  createdAt: string;
}

export interface ResultFile {
  schema: 'exam-result/1';
  attempt: Attempt;
}
