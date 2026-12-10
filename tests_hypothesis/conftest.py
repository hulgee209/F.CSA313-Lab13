from hypothesis import settings

# Тогтмол seed: багш clone хийгээд дахин ажиллуулахад ижил сөрөг жишээ, ижил тоо гарна.
settings.register_profile("lab13", derandomize=True)
settings.load_profile("lab13")
