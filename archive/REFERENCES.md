# RoundPlay sources and inspiration

[Design history](README.md) · [Interactive demos](../DEMOS.md) · [Project home](../README.md)

These are design references and research leads. A working demo on another device does not establish compatibility with a Scout. RoundPlay uses simulated data and original mockups. Third-party code, videos and screenshots stay with their creators.

## Round displays

| Source | What to compare in RoundPlay |
| --- | --- |
| [Matt Green Works • round CarPlay short](https://www.youtube.com/shorts/kKBsZ4bEWuA) and [DigiDial](https://www.mattgreenworks.co.uk/digidial.html) | Look at the bottom dock and where touch targets meet the curve. Compare our early app strip with the factory bezel. |
| [Mattia Confalonieri • One Maker Show](https://github.com/OneMakerShow/round-carplay) · [original creator](https://www.instagram.com/mattia.confalonieri/) | Compare a rectangular projection with vehicle information around it to our edge-to-edge map concept. |
| [Byron Coughlin • motoCarPlay](https://byronthegreat.com/projects/motocarplay/) · [repository](https://github.com/byroncoughlin/motoCarPlay) | Motorcycle display and receiver experiments. Compare the division between instruments and projected content. |
| [Thomas Dye • TDS Car Kit](https://github.com/thomasdye12/tds-car-kit) · [creator videos](https://www.tiktok.com/@thomas_dye) | A second device as a touch display. The repository describes an iPad and an iPhone companion. The original old-phone video was a separate lead. |
| [MotoringFile • MINI OS 9](https://www.motoringfile.com/2024/01/14/first-look-mini-os9-carplay-integration/) | A rectangular CarPlay area inside a round screen with the surrounding space used by the vehicle. Compare with the speed area and swipeable lip. |

## Factory gauge and hardware

- [Indian Motorcycle • 4-inch RIDE COMMAND overview](https://www.youtube.com/watch?v=ex_sFOc979g) and [Indian Motorcycle of El Cajon • display walkthrough](https://www.youtube.com/watch?v=Ro738tQHvpE). Compare the fixed controls, page changes and indicator locations. The Chief overview is a visual reference, not a Scout wiring diagram.
- [Indian • Scout Bobber Limited + Tech](https://www.indianmotorcycle.com/en-us/2025/scout-motorcycles/scout-bobber/limited-tech-specs/) · [4-inch accessory kit 2890837](https://shop.indianmotorcycle.com/en-us/shop/accessories/audio/2890837/) · [Scout manual](https://www.indiancopenhagen.com/fileadmin/templates/model_25/manuals/en/scout-2025.pdf#page=11) · [Polaris display declaration](https://cdn1.polaris.com/globalassets/crp/radio-conformity/pdfs/on-road_rc-3r-display.pdf). Match a spare to its actual label. The accessory kit and individual instrument have different identifiers.
- [2025 Bobber parts diagram](https://www.indianmotorcycleoflafayette.com/Parts/Parts-Finder/indian-motorcycle/motorcycles/2025/scout-bobber-all-options-n25sbb76aa-ba-ca-ea-ja-pa-xa-c76aa-h-p-ba-h-p-ca-h-p-eh-p-jh-p-ph-p-xh-p-d76jb-d-h-p-s-pb-d-h-p-s-xb-d-h-p-s-f70ed-h-f76aa-b-d-h-p-s-ba-b-d-h-p-s-ca-b-d-h-p-s-eb-d-h-s-jh/electrical-speedometer-n25sbb76sbc76sbd76sbf76-202112c/3b482b58-4bf1-49de-a617-0e37feb813e4). Earlier catalog research surfaced 3286933, 3287004 and 3287070. Treat these as lookup leads and confirm fitment independently before buying parts.
- [Indian CarPlay compatibility](https://www.indianmotorcycle.com/es-us/self-help/article/KA-02566/) · [RIDE COMMAND display portal](https://ridecommand.indianmotorcycle.com/en-us/app/display/) · [display updates](https://www.indianmotorcycle.com/es-us/self-help/article/KA-03123/). Map and software updates alone do not prove a third-party receiver can run on the gauge.
- Open questions include actual panel dimensions, bezel markings versus pixels, sunlight legibility of OLED and LED-backlit LCD panels, and independent warning behavior. ESP32 and Raspberry Pi were candidate ideas only.

## CarPlay architecture

Start with [Apple CarPlay](https://developer.apple.com/carplay/), then [Developing CarPlay Systems, Part 1](https://developer.apple.com/videos/play/wwdc2016/722/), [Part 2](https://developer.apple.com/videos/play/wwdc2016/723/) and [Apple’s 2023 systems session](https://developer.apple.com/videos/play/wwdc2023/10150/). These are engineering context for display geometry, audio, input and connection handling. Our launcher, overlays and lower panel are interaction proposals.

## Visual references

- [Apple Maps](https://www.apple.com/maps/), [Google Maps](https://maps.google.com/), [Waze](https://www.waze.com/) and [Drive Smarter](https://drivesmarter.com/) inspired the four navigation studies. Compare color, direction cues and how much of the route stays visible during a call.
- The supplied CarPlay examples included an app launcher, Messages favorites and a player showing “Blossoms” by Meltt from Eternal Embers. RoundPlay uses illustrated cover art, sample contacts and silent controls. [YouTube Music](https://music.youtube.com/) inspired the music shortcut.
- Rider-supplied references included a parked Scout, a curved shift-light bar and a segmented gauge. These led to the narrow tachometer, larger speed readout, optional gear and four lower-panel dots. Original image sources for the two generic gauges were not identified.
- Further reading includes [MotoPlay](https://github.com/marcos4503/motoplay), [a motorcycle owner discussion](https://www.reddit.com/r/IndianMotorcycle/comments/1gxe4gm) and [the DigiDial discussion](https://www.pistonheads.com/gassing/topic.asp?f=6&h=15&t=2133318). These cover different hardware and are not vendor documentation.
