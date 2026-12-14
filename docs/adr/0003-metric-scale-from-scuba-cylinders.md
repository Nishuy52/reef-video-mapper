# Set the Metric Scale from scuba cylinders in the Recordings

The Recordings come from recreational dives, so they do not show objects that divers put on the Site to show scale. The diver with the camera has no dive computer. For this reason, each Survey Cloud receives its Metric Scale from the scuba cylinders of buddy divers that its Recordings show.

## Consequences

- The diameter of a scuba cylinder is approximately 171 mm to 204 mm. The software calculates the average of many measurements.
- If the Recordings show no cylinder, the software uses a depth model. It marks the scale as low confidence.
- In a Site Cloud, a Survey with a good scale can give its scale to a Survey with a bad scale.
- Each cloud records the source of its scale and the possible error.

## Considered Options

- **Objects that divers put on the Site to show scale**: These are the most accurate, but recreational Recordings do not show them.
- **Depth data from a dive computer**: The diver with the camera does not wear one.
- **Fins, masks or the length of a body**: Their sizes change too much. We can add them later if the Recordings do not often show cylinders.
