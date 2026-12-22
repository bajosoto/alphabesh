# Alphabesh

The normal alphabet, drawn in the style of Aurebesh. Made for reading books in Aurebesh with a little help.

![Aurebesh, Alphabesh and hints side by side](docs/preview.png)

There are two fonts, each with a bold version:

- **Alphabesh**: normal letters that match Aurebesh in height, line thickness and shape. Works anywhere.
- **Alphabesh-Hints**: for e-readers that can bold the start of each word (often called focus or bionic reading). The start of each word shows in Alphabesh and the rest in Aurebesh, so you get a hint and still practise.
- **Alphabesh-Bold** and **Alphabesh-Hints-Bold**: the same two with heavier normal letters. In the hints font only the normal letters are heavier, so you can tell at a glance which alphabet a letter belongs to.

![Hints, bold hints and bold side by side](docs/bold.png)

## Download

Get the zip from the [latest release](https://github.com/bajosoto/alphabesh/releases/latest).

## Install

**On a computer:** open `Alphabesh-Regular.ttf` and `Alphabesh-Bold.ttf` (from the `Alphabesh-Bold` folder) and install them. Skip the hints fonts, which only make sense on an e-reader.

**On an e-reader with [CrossPoint](https://github.com/crosspoint-reader/crosspoint-reader):**

1. Copy the folders you want, such as `Alphabesh` and `Alphabesh-Hints`, to `/fonts/` on the SD card, or upload them on the Fonts page over Wi-Fi.
2. Choose the font in **Settings > Reader > Font Family**.
3. For the hints, turn on **Focus Reading**.

Made for CrossPoint 2.1.0 on an Xteink X4 Pro, the only setup it has been used on. CrossPoint can only use `.ttf` fonts on devices with external RAM.

**Other readers:** the hints are a font family with Aurebesh as the regular style and Alphabesh as the bold style. They should work in any app that bolds the start of words and loads the regular and bold files as one family, but this is untested.

## Letters

![All letters](docs/letters.png)

As in the Aurebesh font, small letters are slightly smaller capitals. Numbers, punctuation and most accented Latin letters are included.

## Build

`source/build_alphabesh.py` draws every letter. It needs Python and `fontTools`:

```bash
python source/build_alphabesh.py Alphabesh-Regular.ttf
python source/build_alphabesh.py --bold Alphabesh-Bold.ttf
```

## Credits and license

- **Alphabesh** was made by bajosoto with Claude, an AI model by Anthropic. [SIL Open Font License 1.1](OFL.txt).
- **Aurebesh** (`Aurebesh-Regular.ttf` in both hints folders) is by [SilvinoR](https://github.com/silvinor/font-aurebesh), unmodified except for its file name. [SIL Open Font License 1.1](fonts/Alphabesh-Hints/OFL-Aurebesh.md).

This is a fan project. It is not affiliated with or endorsed by Lucasfilm or Disney.
