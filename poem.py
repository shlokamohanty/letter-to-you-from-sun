# *****************************************************************************
# * | File        :	  Pico_ePaper-3.7.py
# * | Author      :   Waveshare team
# * | Function    :   Electronic paper driver
# * | Info        :
# *----------------
# * | This version:   V1.0
# * | Date        :   2021-06-01
# # | Info        :   python demo
# -----------------------------------------------------------------------------
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documnetation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to  whom the Software is
# furished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS OR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.
#

from machine import Pin, SPI, ADC
from time import sleep
import gc
import framebuf
import utime
import tracery
from tracery.modifiers import base_english
import random

# Display resolution
EPD_WIDTH       = 400
EPD_HEIGHT      = 300

SCK_PIN         = 10
DIN_PIN         = 11
RST_PIN         = 12
DC_PIN          = 8
CS_PIN          = 9
BUSY_PIN        = 13

solar_setting = True

button = Pin(20, Pin.OUT, Pin.PULL_UP)
pot = ADC(Pin(26))


class EPD_4in2_B:
    def __init__(self):
        self.reset_pin = Pin(RST_PIN, Pin.OUT)
        self.busy_pin = Pin(BUSY_PIN, Pin.IN, Pin.PULL_UP)
        self.cs_pin = Pin(CS_PIN, Pin.OUT)
        self.sck_pin = 1
        self.din_pin = 1
        self.width = EPD_WIDTH
        self.height = EPD_HEIGHT
        self.flag = 0

        self.spi = SPI(1, baudrate=4000_000, sck=Pin(SCK_PIN), mosi=Pin(DIN_PIN))
        self.dc_pin = Pin(DC_PIN, Pin.OUT)

        self.buffer_black = bytearray(self.height * self.width // 8)
        self.buffer_red = bytearray(self.height * self.width // 8)
        self.imageblack = framebuf.FrameBuffer(self.buffer_black, self.width, self.height, framebuf.MONO_HLSB)
        self.imagered = framebuf.FrameBuffer(self.buffer_red, self.width, self.height, framebuf.MONO_HLSB)

        self.EPD_4IN2B_Init()
        self.EPD_4IN2B_Clear()
        utime.sleep_ms(500)

    def digital_write(self, pin, value):
        pin.value(value)

    def digital_read(self, pin):
        return pin.value()

    def delay_ms(self, delaytime):
        utime.sleep(delaytime / 1000.0)

    def spi_writebyte(self, data):
        self.spi.write(bytearray(data))

    def module_exit(self):
        self.digital_write(self.reset_pin, 0)

    def gpio_init(self):
        self.spi.deinit()

    def spi_init(self):
        self.spi = SPI(1, baudrate=4000_000, sck=Pin(SCK_PIN), mosi=Pin(DIN_PIN))
        self.dc_pin = Pin(DC_PIN, Pin.OUT)

    # Hardware reset
    def reset(self):
        self.digital_write(self.reset_pin, 1)
        self.delay_ms(200)
        self.digital_write(self.reset_pin, 0)
        self.delay_ms(2)
        self.digital_write(self.reset_pin, 1)
        self.delay_ms(200)

    def send_command(self, command):
        self.digital_write(self.dc_pin, 0)
        self.digital_write(self.cs_pin, 0)
        self.spi_writebyte([command])
        self.digital_write(self.cs_pin, 1)

    def send_data(self, data):
        self.digital_write(self.dc_pin, 1)
        self.digital_write(self.cs_pin, 0)
        self.spi_writebyte([data])
        self.digital_write(self.cs_pin, 1)

    def send_data1(self, buf):
        self.digital_write(self.dc_pin, 1)
        self.digital_write(self.cs_pin, 0)
        self.spi.write(bytearray(buf))
        self.digital_write(self.cs_pin, 1)

    def send_read(self):
        j = 0x00
        self.sck_pin = Pin(SCK_PIN, Pin.OUT)
        self.din_pin = Pin(DIN_PIN, Pin.IN, Pin.PULL_UP)
        self.digital_write(self.dc_pin, 1)
        self.digital_write(self.cs_pin, 0)
        for i in range(0, 8):
            self.digital_write(self.sck_pin, 0)
            j = j << 1
            if(self.digital_read(self.din_pin) == 1):
                j = j | 0x01
            else:
                j = j & 0xfe
            self.digital_write(self.sck_pin, 1)
        self.digital_write(self.cs_pin, 1)
        return j

    def ReadBusy(self):
        print("e-Paper busy")
        if(self.flag == 1):
            while(self.digital_read(self.busy_pin) == 1):
                self.delay_ms(100)
        else:
            while(self.digital_read(self.busy_pin) == 0):
                self.delay_ms(100)
        print("e-Paper busy release")

    def TurnOnDisplay(self):
        if(self.flag == 1):
            self.send_command(0x22)
            self.send_data(0xF7)
            self.send_command(0x20)
            self.ReadBusy()
        else:
            self.send_command(0x12)
            self.delay_ms(100)
            self.ReadBusy()

    def EPD_4IN2B_Init(self):
        i = 0x00
        self.reset()
        self.send_command(0x2F)

        self.delay_ms(100)
        self.gpio_init()
        i = self.send_read()
        print(i)
        self.spi_init()

        if(i == 0x01):
            self.flag = 1
            self.ReadBusy()
            self.send_command(0x12)
            self.ReadBusy()

            self.send_command(0x3C)
            self.send_data(0x05)

            self.send_command(0x18)
            self.send_data(0x80)

            self.send_command(0x11)
            self.send_data(0x03)

            self.send_command(0x44)
            self.send_data(0x00)
            self.send_data(self.width // 8 - 1)

            self.send_command(0x45)
            self.send_data(0x00)
            self.send_data(0x00)
            self.send_data((self.height - 1) % 256)
            self.send_data((self.height - 1) // 256)

            self.send_command(0x4E)
            self.send_data(0x00)
            self.send_command(0x4F)
            self.send_data(0x00)
            self.send_data(0x00)
            self.ReadBusy()

        else:
            self.flag = 0
            self.send_command(0x04)  # POWER_ON
            self.ReadBusy()

            self.send_command(0x00)  # panel setting
            self.send_data(0x0f)

    def EPD_4IN2B_Clear(self):
        high = self.height
        if self.width % 8 == 0:
            wide = self.width // 8
        else:
            wide = self.width // 8 + 1

        total = high * wide
        CHUNK = 100

        if self.flag == 1:
            self.send_command(0x24)
            self.digital_write(self.dc_pin, 1)
            self.digital_write(self.cs_pin, 0)
            for i in range(0, total, CHUNK):
                self.spi.write(bytearray([0xff] * min(CHUNK, total - i)))
            self.digital_write(self.cs_pin, 1)

            self.send_command(0x26)
            self.digital_write(self.dc_pin, 1)
            self.digital_write(self.cs_pin, 0)
            for i in range(0, total, CHUNK):
                self.spi.write(bytearray([0x00] * min(CHUNK, total - i)))
            self.digital_write(self.cs_pin, 1)
        else:
            self.send_command(0x10)
            self.digital_write(self.dc_pin, 1)
            self.digital_write(self.cs_pin, 0)
            for i in range(0, total, CHUNK):
                self.spi.write(bytearray([0xff] * min(CHUNK, total - i)))
            self.digital_write(self.cs_pin, 1)

            self.send_command(0x13)
            self.digital_write(self.dc_pin, 1)
            self.digital_write(self.cs_pin, 0)
            for i in range(0, total, CHUNK):
                self.spi.write(bytearray([0x00] * min(CHUNK, total - i)))
            self.digital_write(self.cs_pin, 1)

        self.TurnOnDisplay()

    def EPD_4IN2B_Display(self, blackImage, redImage):
        high = self.height
        if self.width % 8 == 0:
            wide = self.width // 8
        else:
            wide = self.width // 8 + 1

        total = high * wide
        CHUNK = 100

        if self.flag == 1:
            self.send_command(0x24)
            self.digital_write(self.dc_pin, 1)
            self.digital_write(self.cs_pin, 0)
            for i in range(0, total, CHUNK):
                self.spi.write(blackImage[i:i + CHUNK])
            self.digital_write(self.cs_pin, 1)

            self.send_command(0x26)
            self.digital_write(self.dc_pin, 1)
            self.digital_write(self.cs_pin, 0)
            for i in range(0, total, CHUNK):
                end = min(i + CHUNK, total)
                self.spi.write(bytearray([~redImage[j] & 0xff for j in range(i, end)]))
            self.digital_write(self.cs_pin, 1)
        else:
            self.send_command(0x10)
            self.digital_write(self.dc_pin, 1)
            self.digital_write(self.cs_pin, 0)
            for i in range(0, total, CHUNK):
                self.spi.write(blackImage[i:i + CHUNK])
            self.digital_write(self.cs_pin, 1)

            self.send_command(0x13)
            self.digital_write(self.dc_pin, 1)
            self.digital_write(self.cs_pin, 0)
            for i in range(0, total, CHUNK):
                end = min(i + CHUNK, total)
                self.spi.write(bytearray([~redImage[j] & 0xff for j in range(i, end)]))
            self.digital_write(self.cs_pin, 1)

        self.TurnOnDisplay()

    def Sleep(self):
        if(self.flag == 1):
            self.send_command(0X10)
            self.send_data(0x03)
        else:
            self.send_command(0X50)
            self.send_data(0xf7)
            self.send_command(0X02)
            self.ReadBusy()
            self.send_command(0X07)
            self.send_data(0xA5)


class PoemGeneratorDay:
    def __init__(self):
        self.rules = {
            "origin": "#salutation# #desc#\n\n#closings#,\nSun",
            "desc": ["#eyesdesc#", "#smiledesc#", "#breathdesc#", "#hairdesc#", "#elbowsdesc#", "#sweatsdesc#"],
            "salutation": ["To", "For"],
            "closings": ["Love", "From", "With love", "Affectionately"],

            "recipient_light": ["the light in you", "the gleam in you", "the glow in you"],
            "recipient_smile": ["your #warm_like_adjectives# smile", "your #warm_like_adjectives# grin", "your #warm_like_adjectives# smirk"],
            "recipient_breath": "your morning breath",
            "recipient_hair": ["your #ruffled_synonyms# hair"],
            "recipient_elbows": ["your #ashy_synonyms# elbows"],
            "recipient_sweats": ["your night sweats", "your nighttime sweats", "your nocturnal hot flashes"],

            "greeting2": ["dear", "love", "dearest", "beloved"],

            "warm_like_adjectives": ["fuzzy", "warm", "cozy", "snug", "tender", "soft", "infectious", "kind", "winsome"],
            "big_synonyms": ["big", "large", "enormous", "gigantic", "cosmic", "galactic", "astronomical"],
            "glistening_synonyms": ["glistening", "gleaming", "glittering", "shining", "shimmering", "glowing", "twinkling", "scintillating"],
            "morning_synonyms": ["morning", "daylight", "daybreak", "dawn"],
            "night_synonyms": ["night", "darkness", "dark", "nighttime", "dead of night"],
            "chuckled_synonyms": ["laughed", "giggled", "smiled", "chortled", "cackled"],
            "sunlight_synonyms": ["sunlight", "sun", "sunburst", "daylight", "sunshine"],
            "cold_synonyms": ["cold", "chilly", "icy", "snowy", "crisp", "frosty"],
            "sunset_synonyms": ["sunset", "dusk", "half-light", "evening", "sundown", "nightfall"],
            "ruffled_synonyms": ["ruffled", "messy", "disheveled", "rumpled"],
            "ricocheting_synonyms": ["ricocheting", "bouncing", "caroming", "glancing", "skipping"],
            "tossed_synonyms": ["tossed", "turned", "twisted", "swayed", "toppled", "skidded", "stumbled", "fell", "careened"],
            "divide_synonyms": ["divvy up", "divide", "share", "proportion", "dish out", "split", "measure out"],
            "slumbered_synonyms": ["slumbered", "slept", "rested", "dozed"],
            "warm_feelings": ["warmth", "tenderness", "love", "care", "joy", "sweetness"],
            "sweet_taste_synonyms": ["sweet", "honeyed", "nectarous"],
            "skies_synonyms": ["skies", "blues", "horizons", "skylines"],
            "bitter_taste_synonyms": ["bitter", "tarty", "sour"],
            "lotion_synonyms": ["cream", "lotion", "salve"],
            "changes_synonyms": ["transforms", "changes", "metamorphoses", "transposes"],
            "change_synonyms": ["transformation", "change", "metamorphosis", "transposition"],
            "rough_synonyms": ["rough", "coarse", "gritty", "scaly", "rugged", "sandpapery"],
            "ashy_synonyms": ["ashy", "cold", "paled", "pale", "ashen", "pallid"],
            "easier_synonyms": ["easier", "painless", "smooth", "comfortable"],
            "monsooning_synonyms": ["monsooning", "downpouring", "deluging"],
            "offer_synonyms": ["give", "extend", "offer", "trot out"],
            "bend_synonyms": ["bend", "curl", "veer"],
            "reversed_synonyms": ["reversed", "switched", "overturned"],
            "winds_synonyms": ["currents", "gusts", "drafts", "breezes", "blows", "winds"],
            "held_you_tight_phrases": ["held you tight", "held you close", "snoozled into you", "snuggled into you", "nestled into you", "nuzzled into you"],
            "thunder_and_lightning_phrases": ["thunderbolts and roaring", "sparks and growling", "flashes and rumbling", "thunders and lightning"],
            "keeps_changing_phrases": ["keeps changing", "is ephemeral", "is fleeting", "is transient", "is evanescent"],
            "eye_verbs": ["mirror", "reflect", "embody"],
            "eye_prepositions": ["through", "midst", "amid", "in the thick of", "off", "from"],
            "eye_noun": ["weariness", "exhaustion", "fatigue", "inertia", "torpidity"],
            "fruits": ["strawberries", "raspberries", "blackberries", "cranberries", "bananas", "cherries"],
            "foods": ["beer-washed cheese", "dark chocolate", "peanut butter", "almond butter", "cashew butter"],
            "nature_phrases": ["wet grass", "stiff reed", "clumped seed heads"],

            "eyesdesc": ["#recipient_light#,\n\nYour eyes, #greeting2#, are so #big_synonyms# in the #morning_synonyms.s#, #glistening_synonyms# #eye_prepositions# the #eye_noun#.\nThey #eye_verbs# the #sunlight_synonyms# #glistening_synonyms# #eye_prepositions# your windowpane."],
            "smiledesc": ["#recipient_smile#,\n\nI'll #divide_synonyms# the #warm_feelings# I have to give, keeping a #big_synonyms# #divide_synonyms# just for you, even on #cold_synonyms# winter #morning_synonyms.s#.\nYour laughter is the #warm_like_adjectives# glow that lights the streets, #ricocheting_synonyms# from the snow on the sidewalks."],
            "breathdesc": ["#recipient_breath#,\n\nAt #sunset_synonyms#, I had brought you over some #foods#.\nTempered over low flames, dipped into #fruits#, #bitter_taste_synonyms#, and #sweet_taste_synonyms#, at once.\nThe #morning_synonyms# comes by, and now all that I can taste is yesterday's #warm_feelings#."],
            "hairdesc": ["#recipient_hair#,\n\nWe #tossed_synonyms# and #tossed_synonyms#.\nWe #tossed_synonyms# down the hill, yet #slumbered_synonyms# through the #night_synonyms#.\nYou woke up with your hair #ruffled_synonyms#, and I put my fingers through it to set it for the day as the #sunlight_synonyms# fell on your face.\nBrushing off the #nature_phrases#.\nWe #chuckled_synonyms# at the end of the hill, and the day broke in."],
            "elbowsdesc": ["#recipient_elbows#,\n\nEvery #morning_synonyms#, the skin #keeps_changing_phrases#. \nWe put #lotion_synonyms# on it to make the #change_synonyms# #easier_synonyms# and less #rough_synonyms#. \nEven though the skin #changes_synonyms#, your elbows will still feel the same each time. \nSo when I #offer_synonyms# my arm to you, will you please #bend_synonyms# your elbow?"],
            "sweatsdesc": ["#recipient_sweats#,\n\nIt was that time of year when the #winds_synonyms# #reversed_synonyms#. \nAt #night_synonyms#, there were #thunder_and_lightning_phrases#, and you were #monsooning_synonyms# over. \nBut I like the rain, so I #held_you_tight_phrases# until it ended. \nNow, it's a new #morning_synonyms#, and the #skies_synonyms# have become a kaleidoscope of colors and #sunlight_synonyms# showers."]
        }
        self.grammar = tracery.Grammar(self.rules)
        self.grammar.add_modifiers(base_english)
        self.poem = self.generate()

    def generate(self):
        return self.grammar.flatten("#origin#")

    def __str__(self):
        return self.poem


class PoemGeneratorNight:
    def __init__(self):
        self.rules = {
            "origin": "#salutation# #desc#\n\n#closings#,\nSun",
            "desc": ["#yawndesc#", "#dry_handsdesc#", "#pins_and_needles_desc#",
                     "#hypnic_jerk_desc#", "#clenched_teeth_desc#", "#heavy_limbs_desc#"],
            "salutation": ["To", "For"],
            "closings": ["Love", "From", "With love", "Affectionately"],

            "recipient_yawn": ["your #yawn_descriptors# yawn"],
            "recipient_dry_hands": ["your #dry_synonyms# hands"],
            "recipient_pins_and_needles": ["the pins and needles"],
            "recipient_hypnic_jerk": ["your #hypnic_synonyms#"],
            "recipient_clenched_teeth": ["your #clenched_synonyms# teeth"],
            "recipient_heavy_limbs": ["your #heavy_synonyms# limbs"],

            "greeting2": ["dear", "love", "dearest", "beloved"],

            "warm_like_adjectives": ["fuzzy", "warm", "cozy", "snug", "tender", "soft", "infectious", "kind", "winsome"],
            "yawn_descriptors": ["big", "large", "long", "breathy", "shy", "agonizing", "gaping", "wide", "dainty", "breathy"],
            "eod_descriptors": ["It's the end of the day", "The light has begun to wane", "It's the twilight", "It's nighttime",
                                "It's the night"],
            "hypnic_synonyms": ["hypnic jerks", "sleep twitches", "night starts", "hypnagogic jerks", "myoclonic jerks", "sleep starts"],
            "clenched_synonyms": ["clenched", "tightened", "gripped", "contracted", "clutched", "tensed"],
            "heavy_synonyms": ["heavy", "tired"],
            "dry_synonyms": ["dry", "flaky", "sandpapery", "calloused", "rough"],
            "night_synonyms": ["night", "darkness", "dark", "nighttime"],
            "whisk_yarn_ways": ["Whisk", "Fluff", "Rake through", "Tumble dry"],
            "knit_synonyms": ["knit", "weave", "sew", "stitch"],
            "eye_prepositions": ["through", "midst", "amid", "in the thick of", "off", "from"],
            "tired_synonyms": ["weariness", "exhaustion", "fatigue", "inertia", "torpidity"],
            "slip_synonyms": ["slip", "slide", "skid", "slither", "glide"],
            "house_synonyms": ["roof", "lodge", "house", "home", "cabin", "cottage", "shack"],
            "love_synonyms": ["love", "beloved", "sweet", "honey"],
            "bright_synonyms": ["too bright", "glaring", "blinding", "overbright", "incandescent", "blazing"],
            "river_synonyms": ["river", "stream", "wave"],
            "dried_up_synonyms": ["dried up", "was parched", "drained away", "was bone-dry"],
            "stand_synonyms": ["stand", "sit", "lie", "remain", "wait", "dwell", "wait"],
            "cold_foods": ["ice cream", "gelato", "frozen yogurt", "sorbet"],
            "pain_synonyms": ["pain", "ache", "pang", "sting", "prick", "twinge"],
            "flinch_synonyms": ["flinch", "wince", "squinch"],
            "tingled_synonyms": ["tingled", "clinked", "tinkled", "dinged"],
            "prickling_synonyms": ["Prickling", "Stinging", "Pricking", "Nagging"],
            "warm_feelings": ["warmth", "tenderness", "love", "care"],
            "morning_synonyms": ["morning", "daylight", "daybreak", "dawn", "day"],
            "entangled_synonyms": ["entangled", "intertwined", "tangled", "entwined", "intertwisted", "twisted"],
            "soups": ["french onion", "tomato", "lentil", "bean"],
            "carriage_snyonyms": ["carriage", "rail car", "coach"],
            "gnawed_synonyms": ["gnarled", "gnawed"],

            "yawndesc": ["#recipient_yawn#,\n\n#eod_descriptors#, so I'll spin you a yarn. \n#whisk_yarn_ways# the yarn to soften it again. \nUnwind the threads, so you open your mouth wide in silence and let the #tired_synonyms# #slip_synonyms# away. \nWatch you, as your eyes close, and the yarn #knit_synonyms.s# into your dreams."],
            "dry_handsdesc": ["#recipient_dry_hands#,\n\nI swam through the #river_synonyms#, #love_synonyms#, by our #house_synonyms#. \nWhen the sun was #bright_synonyms#, I saw the riverbed as the water #dried_up_synonyms#. \nSoon, the rain will fall, and the #river_synonyms# will fill. \nYour hands were hard to hold when the #river_synonyms.s# hit, but I'd rather swim with you than #stand_synonyms# on the empty riverbed."],
            "pins_and_needles_desc": ["#recipient_pins_and_needles#,\n\nAnesthesia spared you the #pain_synonyms#. \nYou didn't #flinch_synonyms# as they removed your tooth. \nI brought you #cold_foods#, but you couldn't taste it. \nAt #night_synonyms#, your gums #tingled_synonyms#. \n#prickling_synonyms# more with each hour. \nWhen the sun rises, my #love_synonyms#, you'll taste the #warm_feelings# in the cold and sweet."],
            "hypnic_jerk_desc": ["#recipient_hypnic_jerk#,\n\nYou were holding onto the pole in the #carriage_snyonyms#. \nMy #love_synonyms#, as the train started to move, your feet shifted, and you gripped the pole tightly. \nEventually, you returned to how you stood before, and you overcame the inertia."],
            "clenched_teeth_desc": ["#recipient_clenched_teeth#,\n\nThe corners of your mouth #pain_synonyms.ed# as you tried to bite into the baguette. \nYesterday, you #gnawed_synonyms# on a rock with your teeth, leaving them weathered. \nBut here's some #soups# soup that I also made, letting your teeth rest for the night."],
            "heavy_limbs_desc": ["#recipient_heavy_limbs#,\n\nI nuzzled into you as your eyes #slip_synonyms.ed# into the ephemera between #night_synonyms# and #morning_synonyms#, with your legs #entangled_synonyms# with mine. \nYou let the weight you were carrying over from yesterday go. \nIt landed on a mat that was soft, conforming to it, until it couldn't sink further."]
        }
        self.grammar = tracery.Grammar(self.rules)
        self.grammar.add_modifiers(base_english)
        self.poem = self.generate()

    def generate(self):
        return self.grammar.flatten("#origin#")

    def __str__(self):
        return self.poem


def wrap_text(text, max_chars=49):
    """Split a string into lines of at most max_chars width."""
    words = text.split(' ')
    lines = []
    current = ''
    for word in words:
        if len(current) + len(word) + (1 if current else 0) <= max_chars:
            current = (current + ' ' + word) if current else word
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


if __name__ == '__main__':
    gc.collect()
    epd = EPD_4in2_B()  # create ONCE, reuse forever

    while True:
        gc.collect()
        readings = []
        for _ in range(5):
            readings.append(pot.read_u16())
            utime.sleep_ms(10)
            pot_value = sum(readings) // 5
        solar_setting = pot_value <= 29600
        #print(button.value())
        if button.value() == 1:

            epd.EPD_4IN2B_Clear()

            if solar_setting:
                epd.imageblack.fill(0xff)  # white background
                epd.imagered.fill(0xff)

                gc.collect()
                poem = PoemGeneratorDay()
            else:
                epd.imageblack.fill(0x00)  # black background
                epd.imagered.fill(0xff)

                gc.collect()
                poem = PoemGeneratorNight()

            str_poem = poem.poem
            del poem       # free grammar/rules memory immediately
            gc.collect()

            raw_lines = str_poem.splitlines()
            wrapped_lines = []
            for raw_line in raw_lines:
                if raw_line.strip() == '':
                    wrapped_lines.append('')
                else:
                    wrapped_lines.extend(wrap_text(raw_line, max_chars=49))

            y = 70
            line_height = 12
            max_y = EPD_HEIGHT - line_height

            for line in wrapped_lines:
                if y > max_y:
                    break
                if solar_setting:
                    epd.imageblack.text(line, 5, y, 0x00)  # black text
                else:
                    epd.imageblack.text(line, 5, y, 0xff)  # white text
                y += line_height

            del wrapped_lines, raw_lines, str_poem
            gc.collect()

            epd.EPD_4IN2B_Display(epd.buffer_black, epd.buffer_red)

            utime.sleep_ms(300)  # debounce
