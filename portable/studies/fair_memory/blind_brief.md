Recount from raw files, without seeing any counting script (do not open count.py or any file named second/count, nor any result text).
Files: D:/mindlab/portable/output/fair_memory/<world>/<arm>/<bob>.json, 24 Bobs (71000000 to 71000023).
Each file: plan (one letter for each part: the rule of that part), ends (the step at which each part ends), bites [[step, part, good 1/0], ...] (in snake, snake_hands, buttons every entry is one meal), deaths [[step, part, length of that life, starved 1/0], ...], brains, kept_at, sec.
Worlds: hidden_two, hidden_four, visual_two, snake, buttons, snake_hands. Arms: today, today_more, forgets, no_keep, copies, bank, shared, told (told is absent in snake and buttons).
Definitions, for each file, part 0 is never counted:
- survive: 100 x (1 - starved deaths / deaths) over parts 1 on; 100 when there is no death.
- back: for each part from 1 on whose letter occurred in an earlier part: among the first 20 bites of that part (fewer if fewer), (good - bad) / 20 x 100; mean over those parts.
- new: the same for parts from 1 on whose letter did not occur earlier (0 if there is none).
- food: meals per 1000 steps over parts 1 on.
- food500: only snake_hands: meals in the first 500 steps of parts 2, 3, 4, 5 (counting from 0), times 2 (= per 1000 steps), mean over the four.
Give: mean of every measure for every world and arm; then, over the 24 Bobs paired by number, mean difference with a 99 % bootstrap interval for
 A) bank - today, bank - today_more, bank - forgets in survive and in back in hidden_two, hidden_four, visual_two;
 B) bank - no_keep in back in the same three; C) shared - today_more in survive and back in the three, and shared - bank in survive with a 90 % interval;
 D) bank - today and shared - today in food in snake and buttons, 90 % interval, as a share of today's mean; E) bank - today_more in food500 in snake_hands; F) bank - copies in back in the three.
Write your script and your table to D:/mindlab/portable/output/fair_memory_blind/. Do not say what it means, only the numbers.
