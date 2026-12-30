# English meaning review

These judgments compare English predictions with their references. They are an assistant review, without a fluent speaker checking the Rohingya audio or writing. A pass requires the same main action, participants and essential details. A partial match loses a material detail. A miss changes the central meaning or invents events. A flagged pair needs review before attributing the error to the model.

## Random sample of written inputs

The sample contains 30 of the 500 test rows, selected with seed 742 before decoding. The original model preserved none of the 30 full meanings. For the tuned model I counted five passes, two partial matches, 22 misses and one questionable reference pair. This small check cannot establish an overall accuracy rate.

| TSV line | English reference | Tuned prediction | Assessment | Reason |
|---:|---|---|---|---|
| 2156 | Eating ice cream always puts me in a happy mood. | Eating ice cream is always a pleasure to me. | Pass | The pleasure of eating ice cream is preserved. |
| 4969 | I wonder whether I can add a sentence simply by pressing the Enter key. | I wonder if I can make a paper print out of one of the keys to the exclusive entry? | Miss | Adding a sentence by pressing Enter becomes printing a document. |
| 1622 | They said that they were betrayed. | They said they were disappointed. | Miss | Disappointment is weaker than betrayal and has a different cause. |
| 757 | Jack was lying about that. | Jack lied about it. | Pass | Jack is the person lying in both versions. |
| 4881 | In most cases, car accidents result from lack of sleep. | In the great tribulation, the great tribulation is caused by the abundance of the joys of the world. | Miss | Loses both car accidents and sleep deprivation. |
| 3050 | There are no two people with the same finger prints. | There aren't two people with the same teeth. | Miss | Substitutes teeth for fingerprints. |
| 681 | Why aren't you doing what you're supposed to be doing? | How did you ever get involved in doing things that you didn't do? | Miss | A question about a duty becomes one about involvement. |
| 3862 | You cannot rely upon Jim's words since he tries to please everybody. | You can't fool James into saying that he's trying to make everybody happy. | Miss | Changes Jim to James and changes the reason for distrust. |
| 4546 | Muhammad suggests to Marie that he goes shopping while she watches the children. | Muhammad is third to Marie's opinion when it comes to shopping for kids. | Miss | Loses the proposed arrangement for childcare and shopping. |
| 3135 | He turns off the lights so as not to waste electricity. | He closed the lights in order to avoid breaking the car. | Miss | Replaces conserving electricity with preventing car damage. |
| 4508 | How many is nine minus six? | What's the difference between 3 and 9? | Check pair | The source contains 9 and 3 while the English says nine and six. This cannot isolate a model error. |
| 3321 | We may sleep tonight with light hearts, Caroline! | We're going to sleep on the beach tonight, Caroline! | Miss | Adds a beach and loses the idea of being free of worry. |
| 226 | I'd like to see Tommy do that. | I want Tommy to do that. | Partial | The desire remains, but seeing Tommy do it is omitted. |
| 2218 | You can't destroy the precious bond between mother and child. | You can't limit the amount of sleep you have. | Miss | The parent and child relationship disappears. |
| 947 | I had trouble getting Jacob to do that. | It's hard for me to let Jacob do that. | Miss | Persuading Jacob changes to allowing Jacob. |
| 1507 | We'll settle it our own way. | We're going to make that decision according to our plan. | Partial | Keeps the idea of agency but changes settling something to making a planned decision. |
| 2194 | I am no common prisoner, but the king of this country. Let me go free and ask what you will as your reward. | I am not a child, but a king of this land. Tell me what you think of me, both now and then. | Miss | Loses the prisoner, the request for release and the reward. |
| 428 | Why don't you come in and have a cup of coffee? | Why don't you pour a cup of coffee into your mouth? | Miss | Drops the invitation to come inside. |
| 4865 | Muhammad delivered the package to the orphanage. | Muhammad put the bag in the bag. | Miss | No delivery to the orphanage. |
| 3403 | Jacob threw the apple core into the garbage can. | Jacob put the apple in the pot and put it in the pot. | Miss | An apple core discarded as rubbish becomes an apple placed in a pot. |
| 1819 | You'd like it. | You'll love it. | Pass | The positive prediction survives, though love is stronger than like. |
| 3926 | Even though the posted speed limit was 55 miles per hour, Jack was driving much faster. | By the way, if the scientist could write 55 letters in a row, Jack would have been more likely to have been fired. | Miss | The number remains while its meaning and unit change. |
| 4175 | Alex told a number of off-colour jokes at his farewell dinner, and some of his colleagues were offended. | Alex spoke funny at his final dinner party and didn't seem to like some of his friends. | Miss | Reverses who was upset and loses the cause. |
| 4029 | The dancers look delicate in their white dresses, but they are really as strong as horses. | The soldiers looked like they were spies, but they were terrified. | Miss | The description switches from dancers to soldiers. |
| 1099 | While we were out for a picnic, our house's lock was picked by a thief. | When I was about to get out of jail for eating junk food, I hung up on the roof of our house. | Miss | Changes the break-in to a story about jail. |
| 3179 | President Lincoln wrote all five of these documents. | President Lincoln printed out all five papers. | Miss | Printing is different from authorship. |
| 454 | I've missed my train. | I didn't catch the train. | Pass | The speaker missed the train. |
| 778 | We're not doing anything. | We're not doing anything. | Pass | Matches exactly and preserves the denial. |
| 1446 | Jacob cut the apple in half. | Jacob packed the apple and gave it two packs. | Miss | Cutting an apple in half becomes packing it. |
| 2155 | When meeting a person for the first time, be sure to pay attention to the distance placed between yourself and your partner. | When a man is about to enter the tent of meeting with a woman, keep in mind that you and your husband must not neglect to stay away from the crowd. | Miss | Introduces a marriage and changes the advice. |

## Public video

The 35 existing MMS transcripts correspond to 34 groups of English captions. Windows 24 and 25 share a caption, so they count once. The source is a [Rohingya video by Bengal Creative Media](https://commons.wikimedia.org/wiki/File:Tandil_beyaram_fuk_ki%EF%BC%9F_-_Hygiene_Education_Against_the_Flu_(Rohingya_w._English_Subtitles).webm). These summaries paraphrase the English captions and were never used for fine-tuning, model selection or decoding. Both models missed all 34 full meanings. A simple spelling experiment also yielded no passes. Window times are minutes and seconds from the start of the video.

| Time | Caption meaning | Tuned translation of the original MMS transcript |
|---|---|---|
| 00:01 | What causes flu? The speaker links it to germs. | A cold winter can tell whether the winter is due to winter or not. |
| 00:06 | The germs causing flu are too small to see. | The fingers of the tender dove are sharp at the edges of the head. |
| 00:11 | Germs enter through the mouth and nose, multiply and collect in the respiratory system. | The birds lay their eggs in the sand and lay their eggs in the sand. |
| 00:20 | Germs pass between people. | It's easy for a girl to smile at someone. |
| 00:24 | When someone sneezes or coughs, millions of germs leave through the mouth and nose. | Once upon a time, a rainbow's surface was discovered, or rather it was called a rainbow. |
| 00:33 | The boy sneezes onto the girl’s face. Germs enter through her nose and mouth and multiply in her respiratory system. | The boy's eyes were fixed on the boy's naked body, and he saw that the boy's eyes were dim, and that the boy's eyes were dim, and that the boy's eyes were dim, and that the boy's eyes were dim. |
| 00:49 | The germs multiply at night and the girl falls ill. | The night before dawn, the birds began to sing in the air, and the birds were singing in the air. |
| 00:56 | Germs spread and are present on her face. | This article gives an example of how girls dress. |
| 01:01 | Her father gets germs on his hands when he touches her face. | The girl's father is in the back of the head with the girls. |
| 01:06 | Objects can carry germs. | All these things are completely useless to anyone else. |
| 01:09 | The mother picks up germs by touching the phone. | The child was brought to a state of shock. |
| 01:15 | Germs multiply and pass from the girl to her parents. | The girl was able to swim straight from the beach. |
| 01:19 | The whole family falls ill within days. | Nightmares soon began to appear. |
| 01:24 | Spit can transmit germs. | Can't wait to hear what's in the drawer! |
| 01:27 | Clothes and blankets can spread germs. These are ways transmission happens. | Girls are allowed to wear glasses of gold instead of gold. |
| 01:32 | The entire family is ill and can now infect other people. | With the exception of the elderly, the majority of the patients are able to pass the test. |
| 01:39 | They change their habits once they learn about germs. | Knowing about the birds, they changed Salafía into something else. |
| 01:46 | The mother wipes the baby’s face with a separate clean cloth. | The maid used the usual cleaning to make out the baby's mouth. |
| 01:52 | She uses soap to wash the clothes and blankets. | She gives birth to a child who is old enough to be forgotten. |
| 01:57 | The sun’s heat kills germs as the items dry. | It's cold in the desert, warm in the desert, cold in the desert. |
| 02:01 | The father pays attention to where he spits. | Say you're worried about losing control. |
| 02:05 | He spits away from places where people walk. | The man who has ears to hear, opens the mouth, opens the mouth, shuts the mouth, and opens the mouth. |
| 02:11 | Learning about germs makes him wash his hands and face. | Knowledge of birds is limited to two hundred and fifty-one birds. |
| 02:15 | Germs have not reached the phone. [Caption spans 24 and 25.] | Italians can't be fooled. / There's no trace of the virus. |
| 02:21 | The father washes his hands with soap after touching his sick daughter’s face, before touching his own. They wash their hands often. | Father, after giving birth to a child, has twice as much energy as his own to make up for it's own suffering. |
| 02:32 | This reduces the chance of illness. | It's only when it's convenient for it's sake that it's okay to drink beer. |
| 02:38 | Having learned about germs, the boy covers his nose and mouth for coughs or sneezes. The girl and her family avoid transmission. Their habits change. | The poet is well aware of the beauty of the flower and its beauty as well as its beauty, as well as its beauty, its beauty, its beauty, its beauty, its beauty, its beauty, its beauty, its beauty, its beauty, its beauty, its beauty, its beauty, its beauty, its beauty, its beauty, its beauty, |
| 02:55 | Keeping up those practices prevents illness. | If they don't accept this method, then it's time to quit smoking. |
| 03:00 | Cover the nose and mouth for coughs and sneezes. | The music is pleasing to the tune of the song. |
| 03:04 | Wash hands frequently with soap. | Divide the egg by half an inch. |
| 03:07 | Spit away from where people walk. | Drag the mouse to the left of the screen. |
| 03:10 | Wash clothes and blankets at least weekly. | Divide the cat's body into equal parts. |
| 03:14 | Put blankets in the sun regularly. | Please join the procession at the end of the procession. |
| 03:19 | These practices prevent the spread of germs and illness. | No matter what happens, it won't be easy to find a solution to this problem. |

## Source and license

Written references are from [CLEAR Global / Translators without Borders, Gamayun](https://huggingface.co/datasets/CLEAR-Global/Gamayun-kits/blob/b80906d9440a93b70bb1d4f5b8cf7f9bfea2c8da/parallel/rhg-eng/kit5k.tsv), based on Tatoeba English sentences. The sentence pairs and video are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This review selects rows, normalizes whitespace, groups and paraphrases captions, and adds predictions and assessments.

[All 500 text cases with both predictions](evaluation/test.json) ? [Both sets of video predictions](evaluation/video.json) ? [Format experiment](evaluation/format_check.json)
