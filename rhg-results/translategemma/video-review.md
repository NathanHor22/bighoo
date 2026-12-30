# Rohingya to English on the same video

I checked whether each English prediction retained the main action, participants, negation and essential details without adding a conflicting event. A named person or a single matching noun is insufficient. I used English caption summaries and did not verify the spoken Rohingya. See the [method and results](README.md).

[Bengal Creative Media, Hygiene Education Against the Flu (Rohingya with English subtitles), CC BY 4.0](https://commons.wikimedia.org/wiki/File:Tandil_beyaram_fuk_ki%EF%BC%9F_-_Hygiene_Education_Against_the_Flu_(Rohingya_w._English_Subtitles).webm). The English captions are paraphrased. The transcript comes from MMS. Each prediction was generated from a single speech window. The slash in group 24 joins two independent outputs for one subtitle. Whitespace is simplified here. The JSON files preserve the predictions.

## Review by timestamp

### 00:01–00:05 · Window 1

**Caption meaning**  
What causes flu? The speaker links it to germs.

**MMS transcript**  
thandil hodíyan fukór zóriya óde anan tuáñra hoóifaróne

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | Could you tell the difference between a cold and a thunderstorm? |
| TranslateGemma 4B | No | The poor people of this village are suffering from a severe lack of food. |
| TranslateGemma 12B | No | The cold weather is causing many people to suffer from respiratory illnesses. |
| OPUS-MT Indic | No | आप्र्रा क्रा क्रा क्रा कार |

### 00:06–00:10 · Window 2

**Caption meaning**  
The germs causing flu are too small to see.

**MMS transcript**  
thándilór fuk ókol bicí-bicí cóñço di ítala bóli suké dahá noza

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | tulips are slightly darker than usual. |
| TranslateGemma 4B | No | The main reason for the decline in the number of Rohingya refugees in Italy is |
| TranslateGemma 12B | No | The gentle breeze and the sound of the waves are incredibly soothing. |
| OPUS-MT Indic | No | thándilór fuk ókol bicí-bicí cóço di ítala bóli suké dahá noza |

### 00:11–00:19 · Window 3

**Caption meaning**  
Germs enter through the mouth and nose, multiply and collect in the respiratory system.

**MMS transcript**  
fúkin dásé nakotún mukótún galotún góliyoré gar bítore barí fécor mazezasé zomi zagoi

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | Nightmares are a sign of the presence of a dark cloud in the sky. |
| TranslateGemma 4B | No | The beautiful, colorful fish swam gracefully in the clear water. |
| TranslateGemma 12B | No | The current situation is very difficult, and the suffering of the people is immense. |
| OPUS-MT Indic | No | fúkin dásé nakotún mukótún galotún gólioré gar bítore barí fécor mazezasé zomi zagoi |

### 00:20–00:24 · Window 4

**Caption meaning**  
Germs pass between people.

**MMS transcript**  
é fukín ekzonotú arezonor hañsé fara

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | It depends on the individual. |
| TranslateGemma 4B | No | I think this is a misunderstanding |
| TranslateGemma 12B | No | The current economic situation is very concerning. |
| OPUS-MT Indic | No | é fukín ekzonotú arezonor hañsé fara |

### 00:24–00:31 · Window 5

**Caption meaning**  
When someone sneezes or coughs, millions of germs leave through the mouth and nose.

**MMS transcript**  
ekbar hañcíle ekbar áñcálé tuáñrár galotún nakotún kúthí-kuthí fuk ókol baáiro

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | At the same time, make sure that there are no holes in your gut at all. |
| TranslateGemma 4B | No | One day, a young boy was playing in the street when he saw a group of older children |
| TranslateGemma 12B | No | Once upon a time, a young girl was walking through the forest when she came across a small, hidden clearing. |
| OPUS-MT Indic | No | ekbar hañcíle ekbarácálé tuárár galotún nakotún kúthí-kuthí fukók ókol baáiro |

### 00:33–00:46 · Window 6

**Caption meaning**  
The boy sneezes onto the girl’s face. Germs enter through her nose and mouth and multiply in her respiratory system.

**MMS transcript**  
zehón fuawáye áñcaiyérár fukíin dásé maiyafuar mukób made cíñçi foijé maiyafuar mukótun fukinin nak bái galbái góliyoré barí fécom maze fukíin saigiyoi

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | The boy's eyes were fixed on the boy's naked body and he saw that the boy's eyes were fixed on the ground. |
| TranslateGemma 4B | No | The government's decision to ban the import of foreign goods has had a significant impact on the local economy. The ban has led to a shortage of goods, which has caused prices to rise. |
| TranslateGemma 12B | No | The weather is very hot today, and the humidity is making it feel even hotter. It's the kind of weather that makes you want to stay inside with the air conditioning on. However, some people still prefer to go outside and enjoy the sunshine. |
| OPUS-MT Indic | No | zehón fuawáye áñcaiér fukíin dásé mayyafuar mukób made cíçi foijçé mayafuar mukótun fukinin nak b� |

### 00:49–00:55 · Window 7

**Caption meaning**  
The germs multiply at night and the girl falls ill.

**MMS transcript**  
raitou mazé fukíin baríyoré bicí uigiyógoi ítala bóli maiyafuawá biyarime ógiyóiyehón

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | In the evening, the mass of the students was so high that it was raining, so it was raining. |
| TranslateGemma 4B | No | The following is a list of common phrases used in Rohingya: |
| TranslateGemma 12B | No | The recent heavy rains have caused significant flooding and displacement in the region. |
| OPUS-MT Indic | No | raitou mazé fukíin baríyoré bicí uigiyógoi ítala bóli maiyafuawá biyarime ógiyóyehón |

### 00:56–01:01 · Window 8

**Caption meaning**  
Germs spread and are present on her face.

**MMS transcript**  
tóile fukín fará mesal íbar mukób mazé fuk asé

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | There's a whole spectrum of evidence to this effect. |
| TranslateGemma 4B | No | The toilet is dirty and smells like feces |
| TranslateGemma 12B | No | The toilet is broken, so please don't use it. |
| OPUS-MT Indic | No | tóile fukín fará mesal íbar mukób mazé fuk asé |

### 01:01–01:05 · Window 9

**Caption meaning**  
Her father gets germs on his hands when he touches her face.

**MMS transcript**  
bafe dóijorár maiyafuar mukútun fukín faráiye bafor hátot

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | The girl's father held the girl's girl in his father's hand. |
| TranslateGemma 4B | No | The two main causes of the conflict are religious and ethnic differences. |
| TranslateGemma 12B | No | The two-year-old girl was found dead in her mother's arms. |
| OPUS-MT Indic | No | bafe dóijorár mayayafuar mukútun fukín faráye baátot |

### 01:06–01:09 · Window 10

**Caption meaning**  
Objects can carry germs.

**MMS transcript**  
tói fukó din niín jinic ókolótu nófara

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | none of these things happen overnight. |
| TranslateGemma 4B | No | It was a beautiful day |
| TranslateGemma 12B | No | It's a beautiful day today. |
| OPUS-MT Indic | No | tói fukó din niín jinic ókolótu nófara |

### 01:09–01:12 · Window 11

**Caption meaning**  
The mother picks up germs by touching the phone.

**MMS transcript**  
fuún maiye loiye matúnou fuk faráigiyó

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | The child was born an adult. |
| TranslateGemma 4B | No | The beautiful morning sun |
| TranslateGemma 12B | No | The rain has brought a sense of relief to the parched land. |
| OPUS-MT Indic | No | fún may loiye matúnou fuk farágigiyó |

### 01:15–01:19 · Window 12

**Caption meaning**  
Germs multiply and pass from the girl to her parents.

**MMS transcript**  
maiyafuatún fuk baríyoré bamaré réyó faráiyé

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | The girl was able to swim by herself. |
| TranslateGemma 4B | No | My dear friend, I am writing to you |
| TranslateGemma 12B | No | The weather is getting colder these days. |
| OPUS-MT Indic | No | maiyafuatún fuk baríyoré bamaré réyó faráiyé |

### 01:19–01:22 · Window 13

**Caption meaning**  
The whole family falls ill within days.

**MMS transcript**  
hodin bade goró gucíthiya byarim óigiyé

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | how long has it been since yesterday? |
| TranslateGemma 4B | No | The old man was sitting on the porch, enjoying the sunshine. |
| TranslateGemma 12B | No | I am happy to help you with your translation needs. |
| OPUS-MT Indic | No | Hodin bade goró gucíthiya byarim óigiyé |

### 01:24–01:26 · Window 14

**Caption meaning**  
Spit can transmit germs.

**MMS transcript**  
séfotunú fukíin fará

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | able to handle |
| TranslateGemma 4B | No | The beautiful flowers |
| TranslateGemma 12B | No | This is a difficult phrase to translate without more context. It appears to be Rohingya (Latin script). A possible translation, depending on the intended meaning, could be: "It's a very difficult situation." |
| OPUS-MT Indic | No | séfotunú fukíin fará |

### 01:27–01:32 · Window 15

**Caption meaning**  
Clothes and blankets can spread germs. These are ways transmission happens.

**MMS transcript**  
hosúor hombol ókolótunó fukín fara endila gorí fukín fará

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | criminal offence is punishable by a felony |
| TranslateGemma 4B | No | I want to see the beautiful flowers in the garden |
| TranslateGemma 12B | No | The weather is very hot today, and it will likely remain hot for the next few days. |
| OPUS-MT Indic | No | hosúor hombol ókolótunó fukín fara endala gorí fukín fará |

### 01:32–01:38 · Window 16

**Caption meaning**  
The entire family is ill and can now infect other people.

**MMS transcript**  
górogucíta ókolótun fuk faráiyoré biyarima ógiyói ítara oina zonoré yó biyarima gorífélai faré

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | With the exception of the elderly, the majority of the patients can still be treated differently. |
| TranslateGemma 4B | No | The following is a list of common phrases used in Rohingya: \* "Assalamualaikum" - Peace be upon you \* "How are you?" - How are you doing? \* "Thank you" - Thank you \* "Please" - Please |
| TranslateGemma 12B | No | The environmental pollution caused by factories is a major problem that affects many areas. |
| OPUS-MT Indic | No | górogucíta ókolótun fuk faráiyooré biyarima ógiyói ítara oina zonoré yó biyarima gorífélai faré |

### 01:39–01:44 · Window 17

**Caption meaning**  
They change their habits once they learn about germs.

**MMS transcript**  
fukór babute zani fari bade ítara solafire azot hásolót bodólifeláiy

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | Knowing about the birds, they changed Salafía into something special. |
| TranslateGemma 4B | No | The poor child's life is full of hardship and suffering. |
| TranslateGemma 12B | No | The father scolded his children for not completing their homework. |
| OPUS-MT Indic | No | fukór babute zani fari bade ítara solafire azot hásolót bodólfeláiy |

### 01:46–01:51 · Window 18

**Caption meaning**  
The mother wipes the baby’s face with a separate clean cloth.

**MMS transcript**  
maiye gurabacár muk fusíbolá alada sáf hoór estemal goré

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | The maid will use the appropriate cleaning to fit the mouth of the child. |
| TranslateGemma 4B | No | My dear friend, I am writing to you because I am very concerned about your well-being. |
| TranslateGemma 12B | No | My mother uses a special type of soap for washing clothes. |
| OPUS-MT Indic | No | mayae gurbacár let fusíbolá alada sáf hoór estemal goré |

### 01:52–01:56 · Window 19

**Caption meaning**  
She uses soap to wash the clothes and blankets.

**MMS transcript**  
íbayé sábondiyóré ho suor hombol ókolóré yó dué

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | It's due to the fact that there's still a trace of blood to the body. |
| TranslateGemma 4B | No | I have been working hard to improve my English skills. |
| TranslateGemma 12B | No | The soap smells like flowers. |
| OPUS-MT Indic | No | íbayé sábondióré ho suor hombol ókolóré yó dué |

### 01:57–02:00 · Window 20

**Caption meaning**  
The sun’s heat kills germs as the items dry.

**MMS transcript**  
róitomade fúade belor gorome fuk more

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | sun gives birth to hot springs |
| TranslateGemma 4B | No | I love the way you look |
| TranslateGemma 12B | No | The Rohingya people are facing immense suffering and hardship. |
| OPUS-MT Indic | No | róitomade fúade belor gorome fuk more |

### 02:01–02:05 · Window 21

**Caption meaning**  
The father pays attention to where he spits.

**MMS transcript**  
yá bafi yó séfelaite sai siti féla

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | That's why he thinks that he's going to crash. |
| TranslateGemma 4B | No | I want to tell you about my experience |
| TranslateGemma 12B | No | That's a very interesting question. |
| OPUS-MT Indic | No | आप आप आप आप आप आप आप आप |

### 02:05–02:09 · Window 22

**Caption meaning**  
He spits away from places where people walk.

**MMS transcript**  
maincé zeçé neki áñça uñçá nogoçé éçe sepfala

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | The people who don't cry cry cry cry cry cry out. |
| TranslateGemma 4B | No | I want to know if you have any information about this child |
| TranslateGemma 12B | No | Please provide the Rohingya (Latin script) text you would like me to translate into English. I am ready to assist you. |
| OPUS-MT Indic | No | maincé zeçé neki áñça uçá nogoçé éçe sepfala |

### 02:11–02:14 · Window 23

**Caption meaning**  
Learning about germs makes him wash his hands and face.

**MMS transcript**  
fukór babute zani fari ád dui felai bade muk fusé

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | It is possible to know the difference between two and three sides of the brain. |
| TranslateGemma 4B | No | The poor child was crying, his face streaked with tears |
| TranslateGemma 12B | No | The old man was very happy to see his two grandchildren. |
| OPUS-MT Indic | No | Fukór babute zani farád two felai bade let fusé |

### 02:15–02:20 · Window 24 + 25

**Caption meaning**  
Germs have not reached the phone. [Caption spans 24 and 25.]

**MMS transcript**  
ítala fúnofmare fuk nofará / ar kúnomáre fuk nái

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | impossible to reproduce / ablution |
| TranslateGemma 4B | No | It's a beautiful day / I don't understand |
| TranslateGemma 12B | No | The weather is getting colder. / I cannot fulfill that request. |
| OPUS-MT Indic | No | ítala fúnofmare fuk nofará / ar kúnomáre fuk nái |

### 02:21–02:32 · Window 26

**Caption meaning**  
The father washes his hands with soap after touching his sick daughter’s face, before touching his own. They wash their hands often.

**MMS transcript**  
bafe biyarima zórfawár muk dóri bade átoré sábondi dúifela nizor muk dóribar abótou ítara ehón begúne góno-gono tarár hátoré dúe

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | Father's first impression of a woman's face was that of a double-edged sword, rather than a double-edged sword, they were all arms. |
| TranslateGemma 4B | No | The beautiful, colorful flowers bloomed in the garden, and the birds sang sweetly in the trees. |
| TranslateGemma 12B | No | In the past, when there were no washing machines, people used to wash clothes by hand, which was a very difficult and time-consuming task. They would often use a variety of methods, such as beating the clothes against a stone or rubbing them against a rough surface. |
| OPUS-MT Indic | No | bafe biarima zórfawár leave dóri bade átoré sábondi dúifela nizor leave dóribar abótou ítara ehón begúne gó |

### 02:32–02:36 · Window 27

**Caption meaning**  
This reduces the chance of illness.

**MMS transcript**  
ítala ítarátun yíanor zóriya biyaramwá bicí hoómiki

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | I wonder why they're so mean to me. |
| TranslateGemma 4B | No | It is important to remember that everyone has their own unique experiences and perspectives. |
| TranslateGemma 12B | No | It is important to find alternative ways to help people in need. |
| OPUS-MT Indic | No | ítala ítarátun yíanor zóriya biaramwá bicí hoómiki |

### 02:38–02:55 · Window 28

**Caption meaning**  
Having learned about germs, the boy covers his nose and mouth for coughs or sneezes. The girl and her family avoid transmission. Their habits change.

**MMS transcript**  
byarima fuawáye fukór bábute zani fari bade ebóla íte áñcálé hañcíle nakoré mukoré gúri de ítala maiyafuarére fuk nofara maiyafuatún góror maincórere fuk nofara ítara solafira adot hásulot bodóliféláyé

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | To the extent that the child is well aware of the dangers of being a child, his or her mouth shut and his or her mouth shut, it is only natural for a child to change his or her behavior to a non-native child. |
| TranslateGemma 4B | No | This is a heartbreaking story about a young girl who is forced to work in a factory. She is treated poorly by her employers and her coworkers, and she is often overworked and underpaid. She dreams of one day being able to escape the factory and start a new life for herself, but she knows that it will be difficult to achieve. |
| TranslateGemma 12B | No | In the past, when there were outbreaks of diseases like Ebola, people used to rely on traditional remedies and local healers. These methods often involved the use of herbs and other natural substances. While some of these practices may have provided some relief, they were not always effective in treating the illness. Modern medicine offers more advanced and reliable treatments for diseases like Ebola. |
| OPUS-MT Indic | No | byarima fuawóye fukór bábute zani fari bade ebóla íte áácálé hañcíle nakoré mokoorúri de útala maiyafu |

### 02:55–03:00 · Window 29

**Caption meaning**  
Keeping up those practices prevents illness.

**MMS transcript**  
ítara zodi e torika muzin solilé ar maníle biyaram cáram noóibou

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | If they follow this strategy, then it is unlikely that they will regret it. |
| TranslateGemma 4B | No | The following are some examples of how to use the words "torika," "muzin," "solilé," and "maníle" in different contexts: \* "The torika was very beautiful and elegant." \* "The muzin played a beautiful melody on the flute." \* "The solilé was very happy to see her friends." \* "The maníle was very kind and helpful." |
| TranslateGemma 12B | No | Other methods of dealing with waste and managing resources are also important. |
| OPUS-MT Indic | No | ítara zodi e torika muzin solilé ar maníle biaram cáram noóibou |

### 03:00–03:04 · Window 30

**Caption meaning**  
Cover the nose and mouth for coughs and sneezes.

**MMS transcript**  
hañcíle ar áñcélé nakoré múkore gúri diyo

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | â€œSpecify the outcome. |
| TranslateGemma 4B | No | I want to express my gratitude and appreciation |
| TranslateGemma 12B | No | Please provide the Rohingya (Latin script) text you would like me to translate. I need the text to be able to provide an English translation. |
| OPUS-MT Indic | No | hañcíle ar áññcé nakoré múkore gúri diyo |

### 03:04–03:07 · Window 31

**Caption meaning**  
Wash hands frequently with soap.

**MMS transcript**  
hát ókolóre sábon diyoré bicí bici gorí dúiyo

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | Divide the handler thoroughly by means of the soap. |
| TranslateGemma 4B | No | The old woman was sitting on the porch, watching the children play |
| TranslateGemma 12B | No | The weather is very good today. |
| OPUS-MT Indic | No | hát ókolóre sábon dioré bicí bici gorí dúiyo |

### 03:07–03:10 · Window 32

**Caption meaning**  
Spit away from where people walk.

**MMS transcript**  
áñça uñúça nogoréde zagamaré sepfelaiyo

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | â€œShut up! |
| TranslateGemma 4B | No | The children were playing in the park |
| TranslateGemma 12B | No | Please provide me with the Rohingya (Latin script) text you would like me to translate into English. I am ready to help you. |
| OPUS-MT Indic | No | áñça uñúça nogoréde zagamaré sepfelaiyo |

### 03:10–03:14 · Window 33

**Caption meaning**  
Wash clothes and blankets at least weekly.

**MMS transcript**  
cátafma de homot ekbár hosuor hombol ókolóre dúiyo

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | Divide the catapult into equal parts. |
| TranslateGemma 4B | No | The cat was sleeping peacefully on the windowsill. |
| TranslateGemma 12B | No | The cat jumped down from the roof and landed gracefully on the ground. |
| OPUS-MT Indic | No | átafma de homot ekbár hosuor hombol ókolóre dúiyo |

### 03:14–03:17 · Window 34

**Caption meaning**  
Put blankets in the sun regularly.

**MMS transcript**  
hámicá hombol ókolóre roitomaré fúat diyo

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | volunteers are invited to participate in the event. |
| TranslateGemma 4B | No | I want to spend my vacation with my family. |
| TranslateGemma 12B | No | We are deeply saddened by the recent events. |
| OPUS-MT Indic | No | hámicá hombol ókolóre roitomaré fúat diyo |

### 03:19–03:23 · Window 35

**Caption meaning**  
These practices prevent the spread of germs and illness.

**MMS transcript**  
íinoré manilé fuk ókol nofaráibou ar honó biyaran sóram noóibou

| Model | Meaning preserved? | English prediction |
|---|---|---|
| Dictionary + sentences | No | It is unlikely that there will be any future problems with this system. |
| TranslateGemma 4B | No | I know that many people in Manila are suffering from hunger and poverty, and I want to do something to help. |
| TranslateGemma 12B | No | The forest is full of various types of plants and animals. |
| OPUS-MT Indic | No | íinoré manilé fuk ókol nofaráibou ar honó biyaran sóram noóibou |
