import {readFileSync} from "node:fs";
import {deepStrictEqual} from "node:assert";
import {appFromPackage} from "../build/emu/fwsc.mjs";
const bytes = path => new Uint8Array(readFileSync(path));
deepStrictEqual(appFromPackage(bytes(process.argv[2])), bytes(process.argv[3]));
console.log("FM1-EMU package round trip passed");
