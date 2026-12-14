# Put coral labels in the LAS user class codes

The LAS `classification` field of each point keeps its coral label. The label n gets the class code 64 + n. The ASPRS standard gives a fixed meaning to codes 0 to 63, for example 2 is ground and 9 is water.

## Consequences

- A robot or a LiDAR tool does not read a coral label as a standard class.
- The labels 0 to 191 fit in the codes 64 to 255. DeepReefMap has a maximum of 95 classes.
- To get the label from a code, subtract 64. A code of 0 shows that the point has no label.

## Considered Options

- **Raw labels as the code**: A tool reads label 2 as ground. This is not correct.
- **An extra LAS dimension only**: Many viewers and robot tools do not read extra dimensions.
