import {test} from "node:test";
import assert from "node:assert/strict";
import {formatMetric} from "./metrics.js";
test("missing values are not false zeros",()=>assert.equal(formatMetric(null),"—"));
test("zero is represented",()=>assert.equal(formatMetric(0),"0"));
