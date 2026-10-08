# The layers disagree

A parcel screen looks like a lookup. Pick a parcel, pull each layer, and read off flood, wetlands, slope and transmission. That picture breaks because the layers disagree about where things are.

## The layers are different measurements

Each layer was compiled by a different agency, from a different survey, at a different date and resolution. Assessor parcels are digitized from deeds and plats. Flood zones come from engineering studies mapped at their own scale. Wetlands are photo-interpreted. Elevation is a 10 m grid. Laid on one map, they look like one picture. They are several measurements with several error bars.

The error bars are invisible on the map, and they decide the answer. In the spec's flood example, the flood line carries 30 m of positional error and the parcel line 5 m. Whether the parcel touches the flood zone depends on both.

## Precise is not the same as right

A number that loses its source loses its meaning. The Assessor's own area field puts the demo parcel, a 640-acre section, at 927.9 acres, because that area was measured in Web Mercator, a projection built for drawing maps, not measuring them. The parcel's last sale shows $50,000,000, but that deed carried 61 parcels, so the price is $1,495 an acre, not $78,125. Each number came straight from the source and answers a different question than the one being asked.

So every answer here carries its provenance: the source, the source date, the resolution, the positional error, the method, and the rule that produced the verdict. An analyst sees what each number rests on and decides whether to trust it.

## Uncertainty belongs in the verdict

A screen that ignores positional error turns a coin flip into a pass or a fail. In the spec's flood example, the mapped overlap is 3.0 percent against a 2 percent limit, which fails. Shrink the flood zone by its error and the overlap is zero, which passes. The verdict depends on where the line really sits inside its error band.

One Big Map measures both ends of that band and reports `flag` when the verdict changes inside it. A flag is a finding. It tells the analyst where a site visit or a survey will pay off.

## The analyst keeps the judgment

Most of a screen is procedure: the same lookups, comparisons and thresholds, in the same order. The judgment lives in the thresholds and in what to do with a flag. I automated the procedure and left the judgment where it already lives.

What the analyst gets back is a dossier: every layer's answer about the parcels they asked for, the thresholds that judged them, and a count of the verdicts. It is one report in one shape, so nobody has to relearn how to read it.

Thresholds sit in versioned config that an analyst can read and change, each tagged with how confident it is. Today every value is tagged `guess`, on purpose. They are meant to be argued with.

## Where this comes from

At Intel I reconciled wafer maps. Layout, lithography, electrical test and sort each describe the same wafer in their own coordinates, and they don't line up. Treating them as one map produced confident answers that cost money and engineering time to unwind. Parcel layers are the same problem, measured in miles instead of microns.

## What this does not claim

One Big Map is a screen, not a determination. It doesn't replace a survey, a wetland delineation or a flood study. It tells an analyst which parcels deserve that work, and why.