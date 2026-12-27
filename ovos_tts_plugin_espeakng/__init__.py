import subprocess
from distutils.spawn import find_executable

from ovos_plugin_manager.templates.tts import TTS, TTSValidator
from ovos_utils import classproperty


class EspeakNGTTS(TTS):
    def __init__(self, *args, **kwargs):
        # config may arrive positionally (TTS(config)) or as a kwarg
        config = kwargs.pop("config", None)
        if config is None and args:
            config, args = args[0], args[1:]
        config = config or {}
        # lang is provided via config, not as a TTS.__init__ kwarg
        if "lang" in kwargs:
            config.setdefault("lang", kwargs.pop("lang"))
        config.setdefault("lang", "en-us")
        # espeak variant; the base template otherwise reports voice "default"
        config.setdefault("voice", "m1")
        kwargs["config"] = config
        super().__init__(*args, **kwargs,
                         validator=EspeakNGValidator(self),
                         ssml_tags=["speak", "say-as", "voice",
                                    "audio", "prosody", "break",
                                    "emphasis", "sub",
                                    "tts:style", "p", "s",
                                    "mark"])

        # allow user to override espeak binary path
        self.espeak_bin = self.config.get("binary") or \
                          find_executable("espeak-ng") or \
                          find_executable("espeak")

    def modify_tag(self, tag):
        """Override to modify each supported ssml tag"""
        if "%" in tag:
            if "-" in tag:
                val = tag.split("-")[1].split("%")[0]
                tag = tag.replace("-", "").replace("%", "")
                new_val = str(int(val) / 100)
                tag = tag.replace(val, new_val)
            elif "+" in tag:
                val = tag.split("+")[1].split("%")[0]
                tag = tag.replace("+", "").replace("%", "")
                new_val = str(int(val) / 100)
                tag = tag.replace(val, new_val)
        return tag

    def get_tts(self, sentence, wav_file, lang=None, voice=None, **kwargs):
        lang = lang or self.lang
        voice = voice or self.voice
        options = []
        for key, flag in (("amplitude", "-a"), ("gap", "-g"), ("capital", "-k"),
                          ("pitch", "-p"), ("speed", "-s")):
            value = self.config.get(key)
            if value is not None:
                options.extend([flag, str(value)])
        subprocess.call([self.espeak_bin, "-m", "-w", wav_file, "-v",
                         lang + "+" + voice, *options, sentence])
        return wav_file, None

    @classproperty
    def available_languages(cls) -> set:
        """Return languages supported by this TTS implementation in this state
        This property should be overridden by the derived class to advertise
        what languages that engine supports.
        Returns:
            set: supported languages
        """
        return set(_get_voices().keys())


class EspeakNGValidator(TTSValidator):
    def __init__(self, tts):
        super().__init__(tts)

    def validate_lang(self):
        # TODO
        pass

    def validate_connection(self):
        if not self.tts.espeak_bin:
            # RuntimeError, not ImportError: no module failed to import, an
            # executable is missing from PATH. A caller that wants to tell a
            # broken Python environment from a missing system package cannot
            # do it with ImportError, and an unrelated "except ImportError"
            # can swallow this by accident.
            raise RuntimeError('espeak-ng executable not found. '
                               'please install espeak-ng')

    def get_tts_class(self):
        return EspeakNGTTS


def _get_voices():
    """ helper method to populate plugin voice list """
    espeak = find_executable("espeak-ng") or find_executable("espeak")
    if not espeak:
        # espeak-ng not installed, do not report invalid config options
        return {}

    voice_data = {}
    v = subprocess.check_output([espeak, '--voices']).decode("utf-8")
    for vd in v.split("\n")[1:]:  # skip header
        # this cleans all the extra spaces
        vd = " ".join(_ for _ in vd.split() if _)
        if not vd:
            continue

        # parse relevant keys
        _, lang, _, name, *_ = vd.split(" ")
        name = name.replace("_", " ").title()
        lang2 = lang  # espeak key

        # TODO lang codes should be normalized better
        if len(lang) == 3:
            # what do? 3 letter codes not supported by ovos
            continue
        # merge dialects to the main lang
        if len(lang.split("-")) > 2 or \
                any(len(_) != 2 for _ in lang.split("-")):

            # hack to keep english subdialects sorted
            if lang[:5] in ["en-us", "en-gb"]:
                lang = lang[:5]
            else:
                lang = lang.split("-")[0]

        if lang not in voice_data:
            voice_data[lang] = []

        # add male/female variants to list
        voice_data[lang].append({
            'voice': "m1",
            "lang": lang2,
            "meta": {
                'display_name': name + " Male",
                'gender': "male",
                "priority": 90,
                "offline": True}
        })
        voice_data[lang].append({
            'voice': "f1",
            "lang": lang2,
            "meta": {'display_name': name + " Female",
                     'gender': "female",
                     "priority": 90,
                     "offline": True}
        })

    return voice_data


EspeakNGTTSPluginConfig = _get_voices()

if __name__ == "__main__":
    e = EspeakNGTTS()
    e.validator.validate_connection()

    ssml = """Hello world"""
    e.get_tts(ssml, "espeak.wav")
