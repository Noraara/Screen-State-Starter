# Tune a detector

Start with the two bundled screenshots:

```text
screen-state demo --debug --annotate demo-result.png
screen-state demo --lookalike --debug --annotate lookalike-result.png
```

The positive screenshot finds **Save changes** and **Settings rail**. The lookalike puts a small mint square where a wide button should be and a broad blue stripe where a thin rail should be.

## Diagnose the result

1. **Check the search region.** Open the annotated PNG and verify the blue search rectangle covers the entire target. A region that cuts through the target changes its measured size and shape.
2. **Check the color.** If `matched_pixels` is zero after you confirm the region, sample the center of a solid patch on the target. Start with a low tolerance, then increase it until ordinary color variations are included.
3. **Check the rejected geometry.** The lookalike stripe is 4.6% of the screenshot's width. The border rule allows up to 2%, so it reports the thickness failure. The mint square fails the button's minimum width.
4. **Retest both screenshots.** Save a copy of the [demo rule file](../src/screen_state_starter/demo_data/rules.json), change one setting, and run the two screenshots through the same rule set. For example, changing the rail's `max_thickness` from `0.02` to `0.01` still accepts the demo's thin rail. Changing it to `0.003` rejects even the original and gives you a concrete threshold to diagnose.

```text
screen-state scan src/screen_state_starter/demo_data/screenshot.png --rules rules.json --debug
screen-state scan src/screen_state_starter/demo_data/lookalike.png --rules rules.json --debug
```

For your own UI, keep a screenshot where the element is present and a plausible negative example. Try one more window size before using the rule in a loop. See the [rule reference](rule-format.md) for each threshold's units.
