// The parts of the paper a reader can add. Each id is a section id in issues/<date>.xml. The front page is always in.
// The server accepts only these ids, so page and server always agree.
export const TOPICS = [
  ["ai", "AI you can use", "One practical thing to try, every day"],
  ["puzzle", "Puzzle", "A small one every day, solved in Python"],
  ["economics", "Economics and behaviour", "One idea every day, with small numbers"],
  ["training", "Training", "Tuesdays and Fridays"],
  ["f1", "Formula 1", "Mondays and Thursdays, no race results"],
  ["home", "Slovenia in one minute", "Wednesdays"],
];
export const DAYS = [["mon", "Mon"], ["tue", "Tue"], ["wed", "Wed"], ["thu", "Thu"], ["fri", "Fri"], ["sat", "Sat"], ["sun", "Sun"]];
export const MAX_OTHER = 60;
