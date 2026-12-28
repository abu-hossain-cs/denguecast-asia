# Synthetic harness for the protocol-v2.1 negative binomial distributed lag GAM.
suppressPackageStartupMessages({library(dlnm); library(mgcv)})
set.seed(42)
args <- commandArgs(trailingOnly = TRUE)
x <- read.csv(file.path(args[1], "panel.csv"))
stopifnot(all(x$dataset=="SYNTHETIC_ONLY"), all(startsWith(x$area,"SYN-")))
tr <- which(x$training==1)
te <- which(x$training==0)
stopifnot(length(tr)>30, all(is.na(x$y[te])))
vdf <- as.integer(args[2])
ldf <- as.integer(args[3])
L <- as.integer(args[4])
makebasis <- function(name) {
  h <- as.matrix(x[paste0(name,"_lag",0:L)])
  support <- as.numeric(h[tr,,drop=FALSE])
  cuts <- quantile(support,seq_len(vdf-1)/vdf,names=FALSE)
  crossbasis(h,lag=L,
     argvar=list(fun="ns",knots=cuts,Boundary.knots=range(support)),
     arglag=list(fun="ns",df=ldf))
}
stopifnot(args[5] %in% c("weather", "matched"))
weather <- args[5] == "weather"
x$area <- factor(x$area,levels=unique(x$area[tr]))
form <- y ~ area + case1 + case2 + case3 + case4 + s(phase,bs="cc",k=8)
new <- as.list(x[te,c("area","case1","case2","case3","case4","phase")])
if (weather) {
  temp <- makebasis("temp")
  rain <- makebasis("rain")
  form <- update(form, . ~ . + temp + rain)
  new$temp <- temp[te,,drop=FALSE]
  new$rain <- rain[te,,drop=FALSE]
}
fit <- gam(form, family=nb(link="log"),method="REML",
           data=x,subset=tr,knots=list(phase=c(0,1)),na.action=na.fail)
stopifnot(isTRUE(fit$converged))
mu <- predict(fit,newdata=new,type="response")
write.csv(data.frame(mu=mu,size=fit$family$getTheta(TRUE)),file.path(args[1],"prediction.csv"),
          row.names=FALSE)
if (weather) for (v in c("temp","rain")) {
  z <- as.numeric(as.matrix(x[tr,paste0(v,"_lag",0:L)]))
  grid <- unique(as.numeric(quantile(z,seq(0.05,0.95,length.out=11))))
  cp <- if (v=="temp") crosspred(temp,fit,at=grid,cen=median(z)) else
        crosspred(rain,fit,at=grid,cen=median(z))
  write.csv(data.frame(value=grid,log_rr=cp$allfit,cp$matfit),
            file.path(args[1],paste0(v,".csv")),row.names=FALSE)
}
saveRDS(fit,file.path(args[1],"gam.rds"))
