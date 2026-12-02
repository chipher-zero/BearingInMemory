# Optimisation task instructions

The following are verbatim excerpts of the user-supplied task constraints,
verified against the source messages. They are excerpts from multiple
instructions, not a reconstructed single prompt. Images and unrelated
conversation are excluded. The runnable scripts and protocols specify the
numerical choices required to repeat the search.

## Routing constraints

> Increase the number of interneurones to 6, and the columns accordingly. We are optimising on the memory array level.
>
> I have no idea how will more neurones need to be routed. So, it's an NN training like problem. The weights will have to be 10, 01, or 00 though. That will have to be trained now... Once you determine the correct memory map, use the 6/3/1 and the 6/6/6 configuration to see what is going on

## Interneurone roles

> Just in case you didn't get it, the interneurones can be anything here. Not just inhibitory... That's why I told you train the weights

## Input drive

> 8x excitation looks like it could work. Can you optimise accordingly?

## Opponent response

> That balance that looks like a sinus, I want it as straight as possible

## Routing symmetry

> ALTER THE WEIGHTS! I WANT NO OUTPUT FAVOURED!

## Stochastic leakage constraint

> Run a separate optimisation then. Deterministic leak is strange... Force a lower leakage threshold, but not 1 and run the report again afterwards.

## Executable specification

The task wording motivates a symmetric opponent response. The two-stage
[selection method](README.md) implements explicit objectives, bounds and budgets.
The task does not prescribe every algorithmic choice or establish a global
optimum. Its fitted-response selection objective is not the reported acoustic
accuracy metric; the paper reports nonlinear OL/OR and OR−OL responses,
variability and reversals. Selection arithmetic and deployed arithmetic are
specified separately in the method.
