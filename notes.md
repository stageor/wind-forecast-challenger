# what broke and how i fixed it

## 1. january had only 30 days

- what i wanted: all wind numbers since march 2024, month by month
- problem: i asked eirgrid for 1 january to 31 january, answer started on 2 january. no error, no warning
- why: month of eirgrid is not real month. it is always last 30 days before end date, start date is ignored
- so every month with 31 days would lose its first day, and i would maybe never see it
- how i fixed it: program asks in blocks of 30 days, and counts days that came in each block
- lesson: when data comes from other people, count it

## 2. fight must be fair

- i want to compare my forecast with forecast of eirgrid
- problem: old days on their page have only one forecast, and nobody says when it was made. maybe it was made in evening before, maybe one hour before
- if theirs is newer than mine, they know more than me, and comparison is not fair
- how i fix it: from now on program saves their forecast for tomorrow, with time when i saw it. mine will be saved in same minute

## 3. one hour that does not exist, one hour that comes two times

- eirgrid writes irish time, and irish clock changes two times each year
- spring: clock jumps from 01:00 to 02:00. eirgrid leaves 12 empty values there in three years. it looks like hole, but nothing is missing
- autumn: 01:00 comes two times. eirgrid gives real wind only one time, and nobody says which of two hours it is. i do not guess, both hours go out
- how i fixed it: everything is saved in utc, time without summer and winter clock
- 6 hours of 24,720 are lost with this

## 4. wind that stood still for 8 hours

- on 1 may 2025 from 02:15 to 10:15 every value is 145 megawatt, 33 times same number. after that it jumps to 275
- wind of whole country is never so quiet, so number was stuck. next longest repeat is only 6 values, on calm summer morning with 2 megawatt
- how i fixed it: same number for two hours or longer goes out
- last project had no check for stuck sensor and found 0 of 20. this time i have one

## 5. their old forecasts are not old

- i looked at which time of day forecast of eirgrid makes big jump. 667 of 866 big jumps are at 00:00, 06:00, 12:00 or 18:00 utc
- so they make new forecast four times each day, and old days on their page show newest one. this is my conclusion from numbers, they do not write it
- it means their number for 15:00 can come from 12:00 of same day. mine must be ready one day before
- so for old days i call it eirgrid_newest, and i write that they have advantage. only new days, saved by my program in same minute, are fair fight

## 6. answer was older than page

- one value was empty in my download: 25 december 2026, 23:45. but on page of eirgrid it was already there some minutes before
- so big answer for 30 days was probably older copy, saved on their server. i can not see it from outside, it is my guess
- how i fixed it: newest block is always asked again, next time value is there

## 7. model must not see future

- to learn, model needs weather of old days. easy way is to take real weather of that day, it is free too
- problem: this is cheating. when i make forecast for tomorrow, nobody knows real weather of tomorrow. model would look very good in test and bad in real life
- how i fixed it: open-meteo has archive of old forecasts, what weather services said 1 day and 2 days before. i take only these
- this archive has wind at 100 meters only since march 2024, so my data starts there
- ten places are real wind farms, with coordinates from wikipedia list. they stand in nine counties, and these counties have 80 of 100 megawatt of irish wind power, numbers of wind energy ireland from march 2026
- three weather services, not one: europe, germany and america. when they disagree, forecast is difficult

## 8. what did i know at 21:00

- my forecast for tomorrow will be made at 21:00 utc, evening before. so table must only have weather which was finished at this time
- problem: archive has "1 day before" for every hour. for tomorrow 23:00 this means today 23:00, two hours after my forecast. this is small look into future
- how i saw it: numbers jump at 00:00, 06:00, 12:00 and 18:00, so each of these times starts new weather forecast
- how i fixed it: at 21:00 newest finished one is from 12:00. hours before 18:00 take "1 day before", hours from 18:00 take "2 days before"
- evening hours get older weather with this, so they will be more difficult. but it is honest

## 9. more wind, not always more power

- i put wind in groups and looked at real power of each group
- at 3 meters per second there is almost nothing, between 5 and 12 it climbs fast, after 15 it stays nearly same
- so straight line can not describe it. model must be able to learn curve

## 10. lock exam before first model

- 1,023 days are cut in three parts, in order of time. model never learns from day that comes after exam day
- learning: 8 march 2024 to 31 december 2025, 664 days
- practice: 1 january to 30 june 2026, 181 days. here i try ideas as often as i want
- exam: 1 july to 25 december 2026, 178 days. models see it one time, at end
- this is pushed before first model exists, so nobody can say i moved it later
- honest: i saw averages of exam days while i cleaned data, but no model and no rule was tried on them
- simple rules come first. "tomorrow is like today" misses by 842 megawatt, it is worse than always saying average, 792. wind does not remember yesterday

## 11. my simple list was better than eirgrid. too good to be true

- list without any machine learning misses by 261 megawatt, eirgrid by 318. i did not believe it
- why: forecast of eirgrid is 263 megawatt too high on average, and most in strong wind
- eirgrid says what wind farms could make. but often grid can not take it all, and wind farms are told to make less. eirgrid writes that in first half of 2026 this was 13.2 percent of wind (https://www.eirgrid.ie/news/eirgrid-statement-renewable-integration-and-dispatch-down)
- 13.2 percent would be about 220 megawatt in these days, so it explains most of it
- so it is not fair to say "i beat eirgrid" with this number. they answer other question
- how i fixed it: i correct their forecast with same list trick, learned from learning days. then it misses by 209. this is number i want to beat
- it gets worse over time: in 2024 they were 90 too high, in 2025 160, in spring 2026 already 308. world changes, and model that learned from old days will slowly get wrong too

## 12. first model knows old days too well

- first model is gradient boosting from scikit-learn, 100 small trees, each one repairs mistakes of trees before. it gets only 30 wind speeds
- on days it knows it misses by 144 megawatt, on new days by 234
- why: part of what it learned is real wind, part is only luck of old days. luck does not come back
- if i show only 144, everybody is impressed and number is useless. only new days count
- 234 is better than list without machine learning (261), but not yet better than corrected eirgrid (209)

## 13. my best idea was cheating

- idea: give model also wind of hours around, 1 and 3 hours before and after. miss went from 212 to 205, i was happy
- problem: for 23:00, "one hour after" is 00:00 of next day. its forecast is made at 00:00 of my day, three hours after 21:00. model saw little bit of future
- how i fixed it: hours around may only come from same day
- after that same idea gives 210, not 205. so most of success was cheating
- lesson: when one idea helps very much, first look for leak, then be happy

## 14. six tries, and nobody has won

- mlflow remembers every try: which columns, which settings, how big is miss
- 234 with 30 speeds, 229 with directions, 219 with hour, weekday and day of year, 212 with averages, 208 with whole day, 204 with careful learning
- biggest step was clock. model learns that grid takes less wind when people need less electricity, this is what i think
- 204 is better than corrected eirgrid (209), but lead is only 5. i drew 181 days again and again, 3,000 times: lead can be from -10 to 20. 0 is inside, so it can be luck
- so i do not write "i beat eirgrid". i write "same as eirgrid, on these days"

## 15. old weather costs a lot in evening

- before 18:00 my model misses by 188 and corrected eirgrid by 211
- from 18:00 it is 252 against 203
- why: from 18:00 i take forecast from 2 days before, because "1 day before" is made too late (story 8). archive has nothing between
- in real life i will have newer weather for evening, so i expect it gets better there. new days will show if this is true

## 16. two different students are better than one good student

- small neural network from pytorch: two layers with 128 and 64 neurons. alone it misses by about 213, trees are better with about 204
- same network with other start number gives other result, between 208 and 214 when i tried it. so one network is partly luck
- team of five networks, average of their answers: about 206
- average of trees and team: about 198, better than both
- why: trees and networks make different mistakes. when one is too high and other too low, average is nearer to truth
- lead over corrected eirgrid is now about 10, but range is still about -4 to 25. it looks good, and it is still not proof
- on other computer all these numbers move by about 1, because random numbers and rounding are not same

## 17. final exam: ahead, but not proven

- rules went on github at 11:45:17, result at 11:45:37 on 26 december 2026. nobody can say i changed rules after
- 178 days that no model saw before: my model misses by 176 megawatt, corrected eirgrid by 185, eirgrid without correction by 221
- lead is 9, with other days it could be -3 to 21. 0 is inside. my own rule says: not proven. so i do not say "better than eirgrid"
- for old days eirgrid has newer weather than me, up to 12 hours and more. so to be same as they are is already good
- i was afraid that model knows practice days by heart. but exam was even better than practice (176 and 198). in autumn eirgrid also got better, so days were easier for both
- look at december alone: my model 265, eirgrid without correction 207. model was 158 too low. maybe grid stopped less wind there. this is what drift check must find

## 18. real life is not same as table

- in table i had one row for each hour, ready and clean. for tomorrow i must ask three addresses, and every one can fail
- european weather service finishes its 12:00 run at about 20:20 utc, i looked it up. so my rule with 21:00 was right
- program saves forecast only after 20:00 utc, and it never changes saved forecast. if evening is missed, there is no forecast for this day. hole is more honest than late forecast
- columns must have same order as in learning. i checked it: same weather through both ways gives same numbers

## 19. robot and public score

- every evening at 21:07 utc robot on github makes forecast, saves it and scores days that are over. my mac can be off
- forecast is more important than score. if eirgrid does not send real wind, score waits for next evening, but forecast is saved
- every forecast is scored on same hours. if one of them has no number for one hour, this hour goes out for all
- for first 30 days program writes "too early to say who is better". one lucky week is not proof
- i wrote 9 tests with small made up data. then i broke code in 5 ways on purpose, for example i let model see next day. every time test became red. test that can not become red is worth nothing

## 20. works on my mac, red on github

- first run of robot was red after one minute: no module named pyarrow
- i never wrote pyarrow anywhere. mlflow brought it to my mac, pandas saw it and used it inside my saved model. robot has no mlflow, so it could not open model file
- quick repair would be to install pyarrow on robot too. but then next hidden package breaks it again
- better repair: model file keeps only simple numbers and names, no pandas tables. now it opens everywhere with same scikit-learn and torch
- i tested it with new empty python, which has only packages from requirements.txt. old file gives same error there, new file works, and forecast is exactly same
- lesson: "works on my computer" is no test. test must run on clean computer

## 21. alarm when model becomes worse

- model learned from old days. when world changes, it does not know it. so every evening program looks at last 14 scored days
- two questions: is forecast always too high or too low? is my miss much bigger than miss of corrected eirgrid?
- limits come from practice days: worst 14 days there were 108 megawatt too low, and 1.27 times miss of eirgrid. so i took 120 and 1.4. on practice days alarm never rings
- then i looked at exam days: alarm rings on 24 of 178 days. few days in october and november, and nearly every day from 6 december
- second question did not ring in december, because corrected eirgrid was wrong in same way. with only this question i would miss it. so two different questions are better than one
- there is third alarm: day has forecast but no score after 4 days. program that stops quietly is worst kind of problem

## 22. challenger, and why one win is not enough

- champion is my model. challenger is average of my model and corrected eirgrid. simple idea, nothing to learn
- on old days challenger misses by 182 and 162, champion by 198 and 176. but eirgrid had newer weather on old days, so this is not fair proof. only live days are fair, there both are made at same evening
- first i tried other challenger: take away average mistake of last weeks. on practice days it did not help, so i threw it away
- who looks at score every day finds one lucky day and shouts "won". so i look only after 30, 60, 90 days
- i played this rule 300 times with challenger that is only as good as champion. with one win it became champion in 10 of 100 plays. with two wins one after other only in 5 of 100
- when challenger is really better, it still wins in 94 of 100 plays, but it needs about three months. slow and honest
- rule went on github before first live day

## 23. page that gets numbers by itself

- robot saves new forecast every evening. but github does not build my page again when robot pushes, only when i push. so page would show old forecast forever
- repair: page has no numbers inside. when somebody opens it, it takes newest files from my repository
- before first forecast there is no file. so page shows last exam day and says that first forecast comes in evening. empty page looks broken
- i tried page in five situations: no forecast yet, one forecast, 5 scored days, 40 scored days with alarm, and github does not answer
- on 25 december, day that page shows first, my model lost against corrected eirgrid (366 and 219). i left it like this. page that shows only good days is advertisement

## 24. robot was green, but nothing was saved

- first evening robot had two starts, 21:07 and 22:37 utc. github started them at 00:37 and 01:52, more than 3 hours late. github does not promise exact time
- after midnight "tomorrow" is already other day, and weather for it is not finished. so program only showed forecast and did not save it. this rule was right, i did not change it
- but robot was green, because nothing broke. green only means that program did not crash
- page said "first forecast comes this evening", and next day it was wrong
- repair: seven starts from 17:37 to 23:37. if github is late, early ones arrive in evening. if github is on time, start at 20:37 saves
- with many starts one could come at 20:05, when european weather is not finished. so forecast is saved from 20:30 now, not from 20:00
- page now says only what is always true
