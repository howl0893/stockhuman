# Control and firmware scope

A chess move can be legal while the physical path is obstructed. Keep game state separate from trajectory execution. Use host-side replay and simulated feedback before selecting embedded hardware.

At M6, implement idle, verify, arm, move, settle and fault states. Default outputs off. Require fresh feedback, time limits, current and thermal checks, and manual resynchronization after ambiguous moves. Exercise dropout, reset, blocked paths and invalid commands in replay. Keep hardware shutdown independent. Integrate local engine play before remote services.
