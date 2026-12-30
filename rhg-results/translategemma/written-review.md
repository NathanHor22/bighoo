# Written Rohingya control sample

These are the same 30 test rows sampled for the earlier trial. I compared each English output with the corresponding written English reference using the same main-meaning rule as the video. A partial match counts as a miss. I set aside row 4508 because its source and reference disagree on the numbers. This leaves 29 scored rows. The written examples differ in spelling, topic and style from the video, so the difference in scores cannot measure the cost of speech recognition.

[CLEAR Global, Gamayun kits](https://huggingface.co/datasets/CLEAR-Global/Gamayun-kits/blob/b80906d9440a93b70bb1d4f5b8cf7f9bfea2c8da/parallel/rhg-eng/kit5k.tsv) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Selected rows from the Tatoeba-based kit, with whitespace normalized and predictions and judgments added.

### Row 2156

**Written input**  
Ais kirim haile aa\*ttu hamisha kushi lage.

**English reference**  
Eating ice cream always puts me in a happy mood.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | Yes | Eating ice cream is always a pleasure to me. |
| TranslateGemma 4B | No | The flowers are always so beautiful. |
| TranslateGemma 12B | No | It always feels good to receive a heartfelt message. |
| OPUS-MT Indic | No | And it came to pass, that, behold, two women stood by him. |

### Row 4969

**Written input**  
Aa\*i zainto sai, bana Enter thip sibi yore aa\*i hono ugga lekar shur golai faijjum ne?

**English reference**  
I wonder whether I can add a sentence simply by pressing the Enter key.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | I wonder if I can draw a line just by clicking the Enter button? |
| TranslateGemma 4B | No | Can you please tell me what the correct way to enter the date is? |
| TranslateGemma 12B | No | How can I help you today? What information are you looking for? |
| OPUS-MT Indic | No | Is it possible for me to make it so that I don't have to do this again? |

### Row 1622

**Written input**  
Hitara hoyede hitara duka hail.

**English reference**  
They said that they were betrayed.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | They said they were disappointed. |
| TranslateGemma 4B | No | Every time I see someone sad, I feel sad too. |
| TranslateGemma 12B | No | Everyone is sad because of the situation. |
| OPUS-MT Indic | No | There was a lot of yelling and making a lot of noise. |

### Row 757

**Written input**  
Jack-e iiyaanor babute misa hota hoil.

**English reference**  
Jack was lying about that.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | Yes | Jack lied about it. |
| TranslateGemma 4B | No | Jack, I want to talk to you about something important. |
| TranslateGemma 12B | No | Jack is a very important topic. |
| OPUS-MT Indic | No | Jack-e Ianor babe gets hot with holler. |

### Row 4881

**Written input**  
Beshir bhag mamelat, kaar eksidhen beshi oi takede gum hom oibar zoriya.

**English reference**  
In most cases, car accidents result from lack of sleep.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | Yes | In the vast majority of cases, car accidents are caused by a lack of sleep. |
| TranslateGemma 4B | No | In the morning, I woke up early and went to the market. |
| TranslateGemma 12B | No | The situation is very serious, and there is a great deal of suffering and hardship being experienced by the people. |
| OPUS-MT Indic | No | And as I beheld, there fell upon me many beasts, and upon every creeping thing that is upon the earth, and great powers. |

### Row 3050

**Written input**  
Ekdhilla o\*lor thif-ola dui zon manush nai.

**English reference**  
There are no two people with the same finger prints.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | There aren't two people with identical teeth. |
| TranslateGemma 4B | No | There are two distinct human populations living in this area. |
| TranslateGemma 12B | No | There are two sides to every story. |
| OPUS-MT Indic | No | And the two shall become one flesh: so that they are no longer two, but one flesh. |

### Row 681

**Written input**  
Tua\*ttun zendhilla goribar ash'shil tu\*i hendhilla no'goror kiya?

**English reference**  
Why aren't you doing what you're supposed to be doing?

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | What were you doing that you weren't doing? |
| TranslateGemma 4B | No | What are the main differences between traditional and modern education? |
| TranslateGemma 12B | No | How can we help those who are suffering from poverty and injustice? |
| OPUS-MT Indic | No | tua\*ttun zendhilla goribar ash'shil tu\*i hendhilla no'goor kiya? |

### Row 3862

**Written input**  
Tu\*i Jimsor hotar owre tuakkol gori no'fariba hite beggunore kushi goribolla kushish gorede hetolla.

**English reference**  
You cannot rely upon Jim's words since he tries to please everybody.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | You can't depend on James for an interview because he's trying to impress everybody. |
| TranslateGemma 4B | No | The young man was determined to overcome his poverty and achieve success, no matter the obstacles he faced. |
| TranslateGemma 12B | No | The summer heat can be very uncomfortable, and it's important to take steps to stay cool and hydrated. |
| OPUS-MT Indic | No | tu\*i jimsor hotar owre tuakkol gori no'fariba hite beggunore kushi goribolla kushish gorde hetola. |

### Row 4546

**Written input**  
Muhammad-e Marie're moshora derde hiba ze\*tte fuain sar hetunot hite bazar goitto zar babute.

**English reference**  
Muhammad suggests to Marie that he goes shopping while she watches the children.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | Muhammad is third to Marie's opinion when it comes to shopping for kids. |
| TranslateGemma 4B | No | Muhammad, a young man, was sitting in the market, observing the activity around him. |
| TranslateGemma 12B | No | Marie's husband consulted with a doctor about his wife's persistent stomach pain and digestive problems. |
| OPUS-MT Indic | No | Muhammed-e Marie're moshora derde hiba ze\*te fuain as heunot het bazar goitto zar babute. |

### Row 3135

**Written input**  
Karun borbad nodibolla hite laithgin bon gori diye.

**English reference**  
He turns off the lights so as not to waste electricity.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | He switched off the lights so that the car wouldn't break. |
| TranslateGemma 4B | No | Karun was very kind and generous to everyone he met. |
| TranslateGemma 12B | No | The heavy rain caused significant damage to the crops. |
| OPUS-MT Indic | No | Karun borbad nodibola hit laithgin bon gori diye. |

### Row 4508

**Written input**  
9'ttun 3 haRi zailegoi aar hodun taibo?

**English reference**  
How many is nine minus six?

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | Excluded | What happens if the clock strikes three and stays how long? |
| TranslateGemma 4B | Excluded | What are the main differences between these two types of shoes? |
| TranslateGemma 12B | Excluded | How are you doing today? And how was your day? |
| OPUS-MT Indic | Excluded | 9'tun 3 haRi zilegoi aar hodun taibo? |

### Row 3321

**Written input**  
Caroline, aa\*ra aziya ratiya fatol dil loyore gum zaiyum!

**English reference**  
We may sleep tonight with light hearts, Caroline!

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | We're going to sleep on the beach tonight, Caroline! |
| TranslateGemma 4B | No | Caroline, I'm so sorry for your loss! |
| TranslateGemma 12B | No | Caroline, I'm so sorry to hear about the loss of your pet. |
| OPUS-MT Indic | No | Caroline, aa\*ra aziya ratiya fatol dill loyore gum zaiyum! |

### Row 226

**Written input**  
Tommy-e iiyan gorok aa\*i sai.

**English reference**  
I'd like to see Tommy do that.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | I want Tommy to do that. |
| TranslateGemma 4B | No | Tommy is a talented musician. |
| TranslateGemma 12B | No | Tommy is a very good boy. |
| OPUS-MT Indic | No | Tommy-e Iyan Gorok aa\*i can. |

### Row 2218

**Written input**  
Ma fuar dormiyanor kimoti talukatore tu\*i hotom gori no'fariba.

**English reference**  
You can't destroy the precious bond between mother and child.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | You can't limit the size of your mother's penis. |
| TranslateGemma 4B | No | The beautiful flowers in the garden were blooming profusely. |
| TranslateGemma 12B | No | My mother-in-law's expensive necklace was stolen from her bedroom. |
| OPUS-MT Indic | No | My fur dormiyanor kimoti taluktore tu\*i hotom gori no’fariba. |

### Row 947

**Written input**  
Jacob-ore iiyan goraito zaiyore aa\*ttu moshkil oiye.

**English reference**  
I had trouble getting Jacob to do that.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | It's hard for me to let Jacob do that. |
| TranslateGemma 4B | No | It is very difficult to understand Jacob's words. |
| TranslateGemma 12B | No | It is very difficult to describe Jacob in a few words. |
| OPUS-MT Indic | No | Jacob-ore iyan goraito zaiiore a\*ttu moshkil oiye. |

### Row 1507

**Written input**  
Aa\*rar torika mozin aa\*ra iiyan faisala goriyum.

**English reference**  
We'll settle it our own way.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | We're going to make that decision according to our plan. |
| TranslateGemma 4B | No | "I understand that you are asking about the rules regarding the use of the word 'Aa\*rar'." |
| TranslateGemma 12B | No | The method of cooking and the way it is presented are both important. |
| OPUS-MT Indic | No | aa\*rar torika mozin aa\*ra iian judgmentala goraiyam. |

### Row 2194

**Written input**  
Aa\*i gura-gara hodi no, mogor desh iyanor raza. Aa\*re erido aar mago tu\*i ki bokshish so.

**English reference**  
I am no common prisoner, but the king of this country. Let me go free and ask what you will as your reward.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | I am not a child, but a king of this land. Tell me, please, what shall I do for you? |
| TranslateGemma 4B | No | "Because of this, the country is in a state of emergency. All schools and businesses have been closed." |
| TranslateGemma 12B | No | This is a matter of great importance for our country. We must all forgive and forget. |
| OPUS-MT Indic | No | aa\*\*i guara-gara hodi no, mogor desh yanor raza. aa\*re erido aar mago tu\*i ki bokshish so. |

### Row 428

**Written input**  
Kiyolla tu\*i ek fiyala kofi haito butore no'ayor?

**English reference**  
Why don't you come in and have a cup of coffee?

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | Why don't you pour a cup of coffee into your mouth? |
| TranslateGemma 4B | No | What is the best way to brew a cup of coffee? |
| TranslateGemma 12B | No | How many cups of coffee did you drink today? |
| OPUS-MT Indic | No | What are some of the funniest things you’ve ever done? |

### Row 4865

**Written input**  
Buska gin Muhammad-e etim-hanat dil.

**English reference**  
Muhammad delivered the package to the orphanage.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | Muhammad gave the order for the order. |
| TranslateGemma 4B | No | Buska loved Muhammad very much. |
| TranslateGemma 12B | No | May God have mercy on Muhammad and his family. |
| OPUS-MT Indic | No | Buska gin Muhammad-e etim-hanat Dil. |

### Row 3403

**Written input**  
Jacob-e sef-gular maza gan thoinor hosorar ga\*ddat felai diye.

**English reference**  
Jacob threw the apple core into the garbage can.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | Jacob put the apple juice in the pot and put it in the pot. |
| TranslateGemma 4B | No | Jacob was very upset and started yelling at everyone. |
| TranslateGemma 12B | No | Jacob's children enjoyed the delicious taste of the homemade cake. |
| OPUS-MT Indic | No | Jacob-e sef-gular maza gan tóinor hosorar ga\*ddat felai diye. |

### Row 1819

**Written input**  
Tu\*i iiyan foson goriba.

**English reference**  
You'd like it.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | Yes | You'll love it. |
| TranslateGemma 4B | No | The situation is very dire. |
| TranslateGemma 12B | No | You are doing a great job. |
| OPUS-MT Indic | No | Tu\*\*i iyan foson goriba. |

### Row 3926

**Written input**  
Sainbuthot maze ghondhaye 55 (fonzaish-faa\*s) mail solai faribo hoi leki dileyo, Jack'e aro beshi rahai solat ash'shil.

**English reference**  
Even though the posted speed limit was 55 miles per hour, Jack was driving much faster.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | Writing in science fiction can take an average of 55 emails, Jack was more likely to sleep than he was to. |
| TranslateGemma 4B | No | The main reason for the decline in attendance at the Sunday service was Jack's absence, along with the absence of several other regular attendees. |
| TranslateGemma 12B | No | Despite the initial excitement of having 55 (fifty-five) emails to respond to, Jack felt overwhelmed and discouraged. |
| OPUS-MT Indic | No | And he had upon him an hundred and forty-four cubits, and his height was great, and his raiment was pale, and his raiment was pale, and he saw the sunrising, and the moon shone. |

### Row 4175

**Written input**  
Alex-e hitar akheri ratiyar hanat mozar-mozar hota hoye aar hitar kissu fua\*jja okkolottu gom no'lage.

**English reference**  
Alex told a number of off-colour jokes at his farewell dinner, and some of his colleagues were offended.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | Alex spoke funny at his final supper and some of his friends weren't happy. |
| TranslateGemma 4B | No | Alex had been working late into the night, and he was exhausted. He had also been drinking heavily, which had made him even more tired. |
| TranslateGemma 12B | No | Alex's last night was filled with mixed emotions, and some of his fears remained unaddressed. |
| OPUS-MT Indic | No | Alex-e-Hitar ekhir ratiyar hanat mozar-mozar hota hai aar hitar kissu fu\*ja kokolottu gom no'lage. |

### Row 4029

**Written input**  
Nasoiya ginore dhola fushakot saite komzuroddhoil lage, mogor hitara ghurad dhoil doro.

**English reference**  
The dancers look delicate in their white dresses, but they are really as strong as horses.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | The dancers look like they're drunk, but they're loud enough. |
| TranslateGemma 4B | No | The children were playing in the street, oblivious to the danger that lurked nearby. |
| TranslateGemma 12B | No | The white clouds are gathering in the sky, and the wind is blowing strongly. |
| OPUS-MT Indic | No | Nasoiya ginore shoots phosphorous plants, moth-eaten shrubs, and drywall shrubs. |

### Row 1099

**Written input**  
Aa\*re ze\*tte findhik haibola bair oilam, aa\*rar ghoror thalawa sure bha\*i felail.

**English reference**  
While we were out for a picnic, our house's lock was picked by a thief.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | When I was about to get out of jail for eating junk food, my family pulled out of bed. |
| TranslateGemma 4B | No | "These beautiful flowers bring joy and happiness to everyone who sees them." |
| TranslateGemma 12B | No | The stray dog wandered into the yard, and the chickens scattered in fear. |
| OPUS-MT Indic | No | Now the sound of the trumpet is the sound of many waters, and the voice of one crying in the wilderness, even the voice of one crying in the wilderness, |

### Row 3179

**Written input**  
President Lincoln'e fa\*ssan habos in beggun leikkil.

**English reference**  
President Lincoln wrote all five of these documents.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | Yes | President Lincoln wrote down all five papers. |
| TranslateGemma 4B | No | President Lincoln's famous speech was interrupted. |
| TranslateGemma 12B | No | President Lincoln's speech has just begun. |
| OPUS-MT Indic | No | President Lincoln's fa\*san habos in beggun lekkiil. |

### Row 454

**Written input**  
Aa\*r rel lot no'fai.

**English reference**  
I've missed my train.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | Yes | I didn't catch the train. |
| TranslateGemma 4B | No | It seems like there's a mistake. |
| TranslateGemma 12B | No | And that's all for now. |
| OPUS-MT Indic | No | Aa\*r rel lot no'fai. |

### Row 778

**Written input**  
Aa\*ra kissu no'gorir.

**English reference**  
We're not doing anything.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | Yes | We're not doing anything. |
| TranslateGemma 4B | No | She kissed him. |
| TranslateGemma 12B | No | And that's all for now. |
| OPUS-MT Indic | No | Aa\*ra kissu no'gorir. |

### Row 1446

**Written input**  
Jacob-e sebgulawa haRi dui bhag goijjil.

**English reference**  
Jacob cut the apple in half.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | Jacob packed the apple and gave it two blocks. |
| TranslateGemma 4B | No | Jacob had two beautiful daughters. |
| TranslateGemma 12B | No | Jacob divided the land between his two sons. |
| OPUS-MT Indic | No | Jacob-e sebgulawa hari two goijil. |

### Row 2155

**Written input**  
Ze\*tte ugga manush loi foilar shurur barot dola oiba, kiyal raiba tua\*r aar manush hibar maza-mazi dure taibolla forai no'felaiyo.

**English reference**  
When meeting a person for the first time, be sure to pay attention to the distance placed between yourself and your partner.

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | When a man is gathered together for a feast, beware lest you and the people with him be too careful to stay away from him. |
| TranslateGemma 4B | No | The use of technology has made it possible for people to communicate and share information across vast distances, leading to increased globalization and interconnectedness. |
| TranslateGemma 12B | No | In the past, people used to travel long distances by foot, and the journey was often difficult and dangerous, especially for those who were not accustomed to it. |
| OPUS-MT Indic | No | They will rise up like a great furnace, and like the sand by the shore of the sea, they will heap up for themselves mute. They will be far away from you, far away from you. |
