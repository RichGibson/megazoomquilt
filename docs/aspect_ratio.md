# Aspect ratio

Notes on how the shape of my panoramas has changed, and on working with aspect ratios.
The chart is at `/aspect`, or `/user/<name>/aspect` for one person.

The first section describes the current collection (written December 2026). Everything after it is
my notes from the old panosite project (`template/docs/myesthetic.txt` and `template/docs/aspect_ratio.txt`),
with the wording kept and only the formatting changed.

## What the chart shows now

Rich's 1,032 dated panos. Ratio is width ÷ height, so 1 is square and below 1 is tall. Dates are when the
pano was taken, or uploaded if that isn't known.

| Year | Panos | Median ratio | Square or tall (1.1:1 or narrower) |
|---|---|---|---|
| 2007 | 166 | 3.58 | 3% |
| 2008 | 264 | 2.82 | 3% |
| 2009 | 227 | 2.61 | 8% |
| 2010 | 122 | 2.06 | 16% |
| 2011 | 63 | 1.43 | 40% |
| 2012 | 86 | 1.08 | 52% |
| 2014 | 67 | 1.14 | 45% |
| 2015 | 31 | 1.01 | 55% |

2013, 2016 and 2017 have fewer than five panos each, so they are left out. So are 317 local panos with no date.

- **"More recent gigapans are more square"** holds up. The median fell every year from 2007 to 2012 and has
  stayed close to square since.
- **The gap at 1.9:1** is still there. Only 5 panos fall between 1.90 and 1.95, next to 24 between 1.80 and
  1.85: the hole and the spike. The chart doesn't say why.

---

## My esthetic

How has my esthetic changed over time? Can I quantify the uncountable?

Jay and I are looking at actual stats of my aspect ratios...these are numbers and graphs which are
attempting to explore my esthetic, as evidenced by my choices of subjects and aspect ratios.

There are real variations.

For example, figure: `rich_gigapan_aspect_ratio01.eps`.
This is a histogram of gigapans, where the aspect ratio is less than 5:1, aspect ratio along
the x axis, number of gigapans in that aspect ratio 'bucket' on y.
There is a whole and then a spike...what does it mean :-)

Do my preferred aspect ratios vary with time?

`rich_gigapan_aspect_ratio02.eps` shows aspect ratios sorted, against an arbitrary gigapan count. Where the
line is vertical I took no gigapans in that aspect ratio range.

what is there about the aspect ratio 1.9:1 that I took no gigapans?

Quantifying my artistic taste.

graph 3, aspect ratio compared with gigapan experience.

Did I pick different aspect ratios over time as I learned more? Did I respond to the tools with changes
in creative choices?

the first graphs had the earliest and latest gigapans reversed - so early was to the right, not applicaple
for the histograms...

graph4 aspect ration compared with gigapan experience with lines - the right, more recent, gigapans are more
square, mapping to my experience of doing portraits and more square images of CORE art.

thought: how unique is width and height? can I use them to fingerprint an image?

*(The `.eps` figures are not in the panosite repo.)*

## Generating Gigapan Thumbnails

The GigaPan.com site provides an API which will generate arbitrary sized thumbnails for GigaPan images.

The format is:
http://api.gigapan.org/beta/gigapans/id-w-h.jpg

```
id is the gigapan id
w  desired thumbnail width
h  desired thumbnail height
```

w and h can be up to 2000, so you can use the API to generate 'large' thumbnails, or preview images.

### Aspect Ratio
Multi image panoramas provide many new creative 'knobs.'\* One of them is the ability to control our
image aspect ratio without impacting resolution. (You could always crop an image to any aspect ratio,
but you lost resolution.

But...with every knob comes complexity and responsibility. In the thumbnail case, if you naively  grab a wxh
thumbnail without considering the gigapan's aspect ratio  you will get a letterboxed thumbnail.
The API will return a wxh image with the desired image content centered with black bars above and below
your image.

To get the properly sized image you need to calculate the the width and height to match the image
aspect ratio.

Thumbnails and preview images serve different purposes. You may need an image with specific dimensions, or
a specific aspect ratio. Or you may want the largest image which will fit in a given width or height.

What follows are some commands, tricks, and pointers. I am working in the terminal of a Mac, but these tools
are available for Linux and Windows.

Image Tools

- [ImageMagick](http://www.imagemagick.org/) create, edit, compose, or convert bitmap images
- [FWTools](http://fwtools.maptools.org): Open Source GIS Binary Kit for Windows and Linux
- [ExifTool](http://owl.phy.queensu.ca/~phil/exiftool/) "a platform-independent Perl library plus a command-line application for reading, writing and editing meta information in a wide variety of files."

### Calculate the height or width
Assume you want to get the largest non-letterboxed image you can, up to 2000 pixels.

- Get the image width and height
You can look at the json file of a gigapan at: `http://gigapan.com/gigapans/<gigapan id>.json` from this
you can get the height and width. For my sample image they are 72608x18778.

Select the larger value, width, set it to the max size
w=2000, then the new height, h, will be:
h = height * w/width

It is easier to just show it in code :-)

```
import math
width=72608
height=18778
w=2000
h = height * (float(w)/width)
h = math.ceil( height * (float(w)/width))
h
518.0
```

Then fetch that image:

```
curl -O http://api.gigapan.org/beta/gigapans/33070-2000x518.jpg
```

### Pan and Scan/Tilt and Scan

If you need an image with an exact aspect ratio or specific dimensions you will need to crop and
resize the image. This is the same idea as adjusting widescreen film images to fit on an old school 4:3
television.

For an example, I'll download a 2000x2000 preview of [this gigapan](http://api.gigapan.org/beta/gigapans/33070):

```
curl -O http://api.gigapan.org/beta/gigapans/33070-2000x2000.jpg
```

(or use wget http://api.gigapan.org/beta/gigapans/33070-2000x2000.jpg)

Next use ImageMagick Mogrify :

```
mogrify -extract geometry
```

where geometry is widthxheight+-x offset+-y offset
make a 512x512 image, starting 500 pixel from the left, and 6 pixels from the top.

```
mogrify -extract 512x512+500+6 image2.jpg
```

```
cp 33070-2000x518.jpg i1.jpg
cp 33070-2000x518.jpg i2.jpg
cp 33070-2000x518.jpg i3.jpg
cp 33070-2000x518.jpg i4.jpg
mogrify -extract 500x500+0+18 i1.jpg
mogrify -extract 500x500+500+18 i2.jpg
mogrify -extract 500x500+1000+18 i3.jpg
mogrify -extract 500x500+1500+18 i4.jpg
```

Grabbing the center:

```
mogrify -extract 800x500+600+18 image4.jpg
```

800 pixel wide

---

The GDAL (Geo Data Abstraction Library) tools also provide useful tools.

This creates a 256x256 pixel image, out of a 500x500 pixel area from the middle of the image.

```
gdal_translate  -of jpeg -outsize 256 256 -srcwin 750 18 500 500 33070-2000x518.jpg out2.jpg
```

- `-of` output format
- `-outsize` size of the output image
- `-srcwin` where to take the image xoffset yoffset width height
then source image and output image.

nifty:

```
gdal2xyz.py 113507.jpg  > out.txt
```

Creates xyz stream, also means possibility to use gdal in python.
one line per pixel

---

cropping experiements
static/img/cropwork.py

```
python ./cropwork.py 588-800x800.jpg
```

Last line now gives top margin, test it:

```
gdal_translate -of jpeg -srcwin 0 254 800 546 588-800x800.jpg t2.jpg
```

and look at that image versus the original.
It did crop some :-)
I need not the first non-zero, but the last row with 'lots' of 0. hmmm.

```
cp 588-800x800.jpg work.jpg:w
```

---

crop_work.py dev notes:

Two crops
1. preserve data but get rid of all the 'obvious' crap-ie. an image surrounded by black
2. aggressive-only want image data

cropwork_top_partial.py - looks like it generates a #1 top margin.

next: clean up cropwork.py
cropwork_preserve_top_bottom.py - does #1 'preserve' cropping for top and bottom margin.
`cropwork.py` now generates a gdal_translate command line

next: left/right margins

croptest.sh and croptest2.sh try to run the preserve data crop, then the aggressive crop.
Currently they fail on testimageout5b.jpg

The other tests look pretty good-not perfect, but pretty good.
...

For preserve cropping, can I speed things up by not checking every element?
yes.
`cropwork.py` -skip 10  testimage4.jpg

```
gdal_translate -of jpeg -srcwin 168 0 463 799 testimage4.jpg out.jpg
```

Note: thinking about areas of interest, based on contrast differences between blocks area of interest vary...but how to
distinguish those from random noise? variation of different block sizes?

---

\* [Metamagical Themas, Douglas Hofstadter](https://en.wikipedia.org/wiki/Metamagical_Themas)
"Making variations on a theme is really the crux of creativity." Extrapolation needs creative analogy and that changing context and perspective produces new sets of knobs. "nondeliberate yet nonaccidental slippage," is at the core of creative thought. etc. This blog post is good: ["Knobs, knobs everywhere - just vary a knob to think."](http://regexp.bjoern.org/archives/000215.html)
