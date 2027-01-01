(ns app.core
  (:require [clojure.java.shell :refer [sh]]
            [clojure.xml :as xml]))

(defn run [arg]
  ;; expect: clojure.shell-command
  (sh "bash" "-c" (str "ls " arg)))

(defn load-it [text]
  ;; expect: clojure.read-string
  (read-string text))

(defn parse [input]
  ;; expect: clojure.xml-external-entities
  (xml/parse input))

(defn digest [s]
  ;; expect: clojure.weak-hash
  (.digest (MessageDigest/getInstance "MD5") (.getBytes s)))
