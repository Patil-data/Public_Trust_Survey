load("gss_all.rda")
cols <- c("year","id","age","sex","race","degree","partyid","wtssps","conpress","confed","conlegis","consci","conmedic","coneduc","conbus","conjudge","conarmy")
s <- gss_all[, intersect(cols, names(gss_all))]
rm(gss_all); gc()
for (n in names(s)) s[[n]] <- as.vector(unclass(s[[n]]))
write.csv(s, "data/gss_subset.csv", row.names=FALSE)
