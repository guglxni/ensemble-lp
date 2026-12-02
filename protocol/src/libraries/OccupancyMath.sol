// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

library OccupancyMath {
    function binForTick(int24 tick, int24[4] memory cuts) internal pure returns (uint8) {
        if (tick < cuts[0]) return 0;
        if (tick < cuts[1]) return 1;
        if (tick < cuts[2]) return 2;
        if (tick < cuts[3]) return 3;
        return 4;
    }
}
