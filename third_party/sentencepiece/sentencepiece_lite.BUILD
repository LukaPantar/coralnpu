load("@rules_cc//cc:defs.bzl", "cc_library")

package(default_visibility = ["//visibility:public"])

genrule(
    name = "schema_gen",
    srcs = ["lite/sentencepiece_lite.fbs"],
    outs = ["lite/sentencepiece_lite_generated.h"],
    cmd = "$(location @flatbuffers//:flatc) -c --gen-object-api -o $(@D) $(location lite/sentencepiece_lite.fbs)",
    tools = ["@flatbuffers//:flatc"],
)

cc_library(
    name = "sentencepiece_lite",
    srcs = ["lite/sentencepiece_lite.cc"],
    hdrs = [
        "lite/sentencepiece_lite.h",
        ":schema_gen",
    ],
    copts = ["-std=c++20"],
    includes = ["lite"],
    deps = ["@flatbuffers//:runtime_cc"],
    # deps = ["@flatbuffers"],
)
