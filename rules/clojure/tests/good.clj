(ns app.core
  (:require [clojure.java.shell :refer [sh]]
            [clojure.edn :as edn]))

(defn run [arg]
  (sh "ls" "-l" arg))

(defn load-it [text]
  (edn/read-string text))

(defn digest [s]
  (.digest (MessageDigest/getInstance "SHA-256") (.getBytes s)))
