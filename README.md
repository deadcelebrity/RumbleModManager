# Rumble Mod Manager
An Attack on Titan 3 mod manager for mods made with [eArmada8's fdata_tools](https://github.com/eArmada8/yumia_fdata_tools).

## Features
* Mod management
* Mod renaming
* Function log
* Original file restoration
* Probably works with games that have similar file structures

## Planned Features
* Launch button
* Mod ordering
* Mod images and metadata
* 1-Click Install support
* Mod creation streamlining

## Requirements
* Attack on Titan 3 on PC

## Mod Requirements
* Mod file pairs must have the same 8-digit hexadecimal name that cannot be the same as another mod's, or the game's own *.fdata* files.
  
## Setup
To set up, simply use the "*Choose release folder*" button and select your game's "*release*" folder (AOT3\asset\fdata\release). 

## Usage
* Add mods with the respective button by choosing the folder that the mod's *.fdata* and *.yumiamod.json* reside in. This will add all mods within the folder to the mod list.
* Enable/disable mods with their checkbox. Disabled mods are placed in *RMBL_disabled_mods* for safe keeping.
* The "*Disable Mod*" button will disable all mods, and also restore the altered files to their original version.
* Right-click to view mod files, rename, and delete mods.

## Disclosure
Because I am fairly new to Python, this project was largely learning new things. My main sources were YouTube, Stack Overflow, and other forums. In a small number of cases where I hit roadblocks, Google's AI overview provided direction. Every line was still written by myself, and nothing was ever fed into a LLM.
