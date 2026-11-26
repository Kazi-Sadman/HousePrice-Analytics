# =====================================================================
#  House Price Data Preparation, Analysis and Prediction  (R)
#  Authors: Tanvir Rahman, Kazi Sadman
#
#  Run from RStudio (set the working directory to the project root or to
#  the r/ folder - the script finds the data either way).
#  Requires: MASS  (install.packages("MASS") if missing)
# =====================================================================

set.seed(42)
options(stringsAsFactors = FALSE)

# ---- locate project folders -----------------------------------------
root <- if (basename(getwd()) == "r") ".." else "."
data_path <- file.path(root, "data", "HousePrices.csv")
if (!file.exists(data_path)) data_path <- file.path(root, "HousePrices.csv")
out_dir <- file.path(root, "outputs")
dir.create(out_dir, showWarnings = FALSE)

# Helper: draw a base-R plot on screen AND save it as a PNG in outputs/
save_plot <- function(file, expr, width = 900, height = 600) {
  expr_sub <- substitute(expr)
  eval(expr_sub, parent.frame())                       # on screen
  png(file.path(out_dir, file), width = width, height = height, res = 120)
  eval(expr_sub, parent.frame())                       # to file
  invisible(dev.off())
}

# =====================================================================
# STEP 1: LOAD AND EXPLORE
# =====================================================================
df_raw <- read.csv(data_path, stringsAsFactors = FALSE)
df_raw$rownames <- NULL

cat("=========== STEP 1: RAW DATA OVERVIEW ===========\n")
cat("Rows:", nrow(df_raw), " Columns:", ncol(df_raw), "\n")
str(df_raw)
print(head(df_raw))

numeric_cols     <- c("price", "lotsize", "bedrooms", "bathrooms", "stories", "garage")
categorical_cols <- c("driveway", "recreation", "fullbase", "gasheat", "aircon", "prefer")

df_raw[categorical_cols] <- lapply(df_raw[categorical_cols], factor)

cat("\nExisting missing values per column:\n")
print(colSums(is.na(df_raw)))

# =====================================================================
# STEP 2: MISSING VALUES (introduced on purpose for practice)
# =====================================================================
df_missing <- df_raw
df_missing$price[c(10, 50, 100)]     <- NA
df_missing$lotsize[c(20, 70, 150)]   <- NA
df_missing$driveway[c(30, 90, 180)]  <- NA
df_missing$aircon[c(40, 120, 200)]   <- NA

cat("\n=========== STEP 2: MISSING VALUES INTRODUCED ===========\n")
cat("Missing in price     :", sum(is.na(df_missing$price)), "\n")
cat("Missing in lotsize   :", sum(is.na(df_missing$lotsize)), "\n")
cat("Missing in driveway  :", sum(is.na(df_missing$driveway)), "\n")
cat("Missing in aircon    :", sum(is.na(df_missing$aircon)), "\n")

# (a) discard incomplete rows
df_discard <- na.omit(df_missing)
cat("\nRows after discarding missing values:", nrow(df_discard), "\n")

# (b) impute: mean for numbers, mode for categories
Mode <- function(x) names(sort(table(x), decreasing = TRUE))[1]

df_imputed <- df_missing
df_imputed$price[is.na(df_imputed$price)]     <- mean(df_imputed$price, na.rm = TRUE)
df_imputed$lotsize[is.na(df_imputed$lotsize)] <- mean(df_imputed$lotsize, na.rm = TRUE)
df_imputed$driveway[is.na(df_imputed$driveway)] <- Mode(df_imputed$driveway)
df_imputed$aircon[is.na(df_imputed$aircon)]     <- Mode(df_imputed$aircon)

cat("\n=========== AFTER IMPUTATION ===========\n")
cat("Missing values left:", sum(is.na(df_imputed)), "\n")

df <- df_imputed

# =====================================================================
# STEP 3: NOISY / INVALID DATA (introduced on purpose) AND CLEANING
# =====================================================================
df_noisy <- df
df_noisy$bathrooms[c(15, 80, 200)] <- c(10, -2, 15)
df_noisy$aircon <- as.character(df_noisy$aircon)
df_noisy$aircon[c(25, 100, 250)] <- c("maybe", "unknown", "abc")

cat("\n=========== STEP 3: NOISE INJECTED ===========\n")
cat("Noisy bathrooms:", df_noisy$bathrooms[c(15, 80, 200)], "\n")
cat("Noisy aircon   :", df_noisy$aircon[c(25, 100, 250)], "\n")

df_clean <- df_noisy
median_bath <- median(df_clean$bathrooms[df_clean$bathrooms >= 1 & df_clean$bathrooms <= 4])
df_clean$bathrooms[df_clean$bathrooms < 1 | df_clean$bathrooms > 4] <- median_bath

mode_aircon <- Mode(df_clean$aircon[df_clean$aircon %in% c("yes", "no")])
df_clean$aircon[!(df_clean$aircon %in% c("yes", "no"))] <- mode_aircon
df_clean$aircon <- factor(df_clean$aircon)

cat("\nAfter cleaning -> bathrooms range:", min(df_clean$bathrooms), "-", max(df_clean$bathrooms), "\n")
cat("After cleaning -> aircon levels  :", levels(df_clean$aircon), "\n")

df <- df_clean

# =====================================================================
# STEP 4: VALIDATE THE DATA
# =====================================================================
cat("\n=========== STEP 4: INVALID DATA CHECK ===========\n")
cat("Invalid price (<=0)     :", sum(df$price <= 0), "\n")
cat("Invalid lotsize (<=0)   :", sum(df$lotsize <= 0), "\n")
cat("Invalid bedrooms (<=0)  :", sum(df$bedrooms <= 0), "\n")
cat("Invalid bathrooms (<1 or >4):", sum(df$bathrooms < 1 | df$bathrooms > 4), "\n")
cat("Invalid stories (<=0)   :", sum(df$stories <= 0), "\n")
cat("Invalid garage (<0)     :", sum(df$garage < 0), "\n")
print(sapply(df[categorical_cols], function(col) sum(!(as.character(col) %in% c("yes", "no")))))

write.csv(df, file.path(out_dir, "cleaned_house_prices.csv"), row.names = FALSE)

# =====================================================================
# STEP 5: NORMALISATION, ENCODING AND LOG TRANSFORM
# =====================================================================
cat("\n=========== STEP 5: NORMALIZATION & TRANSFORMATION ===========\n")
MinMax <- function(x) (x - min(x)) / (max(x) - min(x))

df_norm <- df
df_norm$lotsize <- MinMax(df$lotsize)
cat("Normalised lotsize range:", range(df_norm$lotsize), "\n")
write.csv(df_norm, file.path(out_dir, "normalized_house_prices.csv"), row.names = FALSE)

binary_cols <- c("driveway", "recreation", "fullbase", "gasheat", "aircon", "prefer")
df[binary_cols] <- lapply(df[binary_cols], function(x) ifelse(as.character(x) == "yes", 1, 0))

cat("\nCategorical variables converted to 0/1:\n")
print(head(df[binary_cols]))

skewness <- function(x) { m <- mean(x); s <- sqrt(mean((x - m)^2)); mean(((x - m) / s)^3) }

df_log <- df
df_log$price_log <- log(df$price)
cat("\nSkewness of price     :", round(skewness(df$price), 3), "\n")
cat("Skewness of log(price):", round(skewness(df_log$price_log), 3), "\n")

save_plot("05_price_before_after_log.png", {
  par(mfrow = c(1, 2))
  hist(df$price, main = "Price", xlab = "Price", col = "lightblue", breaks = 30)
  hist(df_log$price_log, main = "log(Price)", xlab = "log(Price)", col = "lightgreen", breaks = 30)
  par(mfrow = c(1, 1))
}, width = 1200, height = 520)

# =====================================================================
# STEP 6: OUTLIER DETECTION (IQR method)
# =====================================================================
cat("\n=========== STEP 6: OUTLIER DETECTION (IQR method) ===========\n")
Q1 <- quantile(df$price, 0.25)
Q3 <- quantile(df$price, 0.75)
IQR_price <- Q3 - Q1
Lower <- Q1 - 1.5 * IQR_price
Upper <- Q3 + 1.5 * IQR_price
cat("Lower bound:", Lower, " Upper bound:", Upper, "\n")
cat("Price outliers:", sum(df$price < Lower | df$price > Upper), "\n")

save_plot("06_price_boxplot.png",
          boxplot(df$price, main = "Boxplot of Price", ylab = "Price", col = "lightblue"))

# =====================================================================
# STEP 7: DESCRIPTIVE STATISTICS AND PLOTS
# =====================================================================
cat("\n=========== STEP 7: DESCRIPTIVE STATISTICS ===========\n")
print(summary(df))
print(table(df$driveway))
print(table(df$aircon))

save_plot("07_bedrooms_barplot.png",
          barplot(table(df$bedrooms), main = "Bedrooms", xlab = "Number of Bedrooms",
                  ylab = "Frequency", col = "lightblue"))
save_plot("08_lotsize_hist.png",
          hist(df$lotsize, main = "Histogram of Lotsize", xlab = "Lotsize", col = "lightgreen"))
save_plot("09_price_vs_bedrooms.png",
          plot(df$bedrooms, df$price, main = "Price vs Bedrooms", xlab = "Bedrooms",
               ylab = "Price", pch = 19, col = "red"))
save_plot("10_price_vs_garage.png",
          plot(df$garage, df$price, main = "Price vs Garage", xlab = "Garage",
               ylab = "Price", pch = 19, col = "darkgreen"))
save_plot("11_price_vs_bathrooms.png",
          plot(df$bathrooms, df$price, main = "Price vs Bathrooms", xlab = "Bathrooms",
               ylab = "Price", pch = 19, col = "purple"))
save_plot("12_price_density.png",
          plot(density(df$price), main = "Density Plot of Price", xlab = "Price", col = "red", lwd = 2))

# =====================================================================
# STEP 8: TRAIN / TEST SPLIT (80 / 20)
# =====================================================================
cat("\n=========== STEP 8: TRAIN/TEST SPLIT ===========\n")
set.seed(42)
train_idx  <- sample(1:nrow(df), 0.8 * nrow(df))
train_data <- df[train_idx, ]
test_data  <- df[-train_idx, ]

cat("Training set:", nrow(train_data), "rows (", round(100 * nrow(train_data) / nrow(df), 1), "% )\n")
cat("Testing set :", nrow(test_data), "rows (", round(100 * nrow(test_data) / nrow(df), 1), "% )\n")

write.csv(train_data, file.path(out_dir, "train_data.csv"), row.names = FALSE)
write.csv(test_data,  file.path(out_dir, "test_data.csv"),  row.names = FALSE)

# =====================================================================
# STEP 9: FEATURE SELECTION (stepwise regression)
# =====================================================================
cat("\n=========== STEP 9: FEATURE SELECTION (stepwise regression) ===========\n")
library(MASS)

full_model <- lm(price ~ lotsize + bedrooms + bathrooms + stories + garage +
                   driveway + recreation + fullbase + gasheat + aircon + prefer,
                 data = train_data)

step_model <- stepAIC(full_model, direction = "both", trace = FALSE)

selected_features <- names(coef(step_model))[-1]
cat("Selected features:\n")
print(selected_features)
print(summary(step_model))

# =====================================================================
# STEP 10: MODEL TRAINING AND EVALUATION  (completes the prediction task)
# =====================================================================
cat("\n=========== STEP 10: MODEL EVALUATION ===========\n")

evaluate <- function(actual, predicted) {
  c(RMSE = sqrt(mean((actual - predicted)^2)),
    MAE  = mean(abs(actual - predicted)),
    R2   = 1 - sum((actual - predicted)^2) / sum((actual - mean(actual))^2))
}

# Model A: full linear model on price
pred_full <- predict(full_model, newdata = test_data)

# Model B: stepwise-selected linear model on price
pred_step <- predict(step_model, newdata = test_data)

# Model C: stepwise-selected features, modelling log(price) then converting back
log_formula <- as.formula(paste("log(price) ~", paste(selected_features, collapse = " + ")))
log_model   <- lm(log_formula, data = train_data)
pred_log    <- exp(predict(log_model, newdata = test_data))

results <- rbind(
  "Full linear model"             = evaluate(test_data$price, pred_full),
  "Stepwise linear model"         = evaluate(test_data$price, pred_step),
  "Stepwise log(price) model"     = evaluate(test_data$price, pred_log)
)
results <- round(results, 4)
print(results)

best_name <- rownames(results)[which.max(results[, "R2"])]
cat("\nBest model on the test set:", best_name, "\n")
write.csv(data.frame(Model = rownames(results), results, row.names = NULL),
          file.path(out_dir, "model_metrics_r.csv"), row.names = FALSE)

# Actual vs predicted plot for the stepwise log model
save_plot("13_actual_vs_predicted.png", {
  plot(test_data$price, pred_log, main = "Actual vs Predicted Price (test set)",
       xlab = "Actual price", ylab = "Predicted price", pch = 19, col = "steelblue")
  abline(0, 1, col = "orange", lwd = 2, lty = 2)
})

# ---- predict a new house -------------------------------------------
new_house <- data.frame(
  lotsize = 5000, bedrooms = 3, bathrooms = 1, stories = 2, garage = 1,
  driveway = 1, recreation = 0, fullbase = 0, gasheat = 0, aircon = 0, prefer = 0
)
predicted_price <- exp(predict(log_model, newdata = new_house))
cat("\nPredicted price for the example house: $", format(round(predicted_price), big.mark = ","), "\n")

# =====================================================================
# STEP 11: SAVE PROCESSED DATA
# =====================================================================
write.csv(df_log, file.path(root, "df_log.csv"), row.names = FALSE)
write.csv(df_log, file.path(out_dir, "df_log.csv"), row.names = FALSE)
cat("\nAll outputs saved in:", normalizePath(out_dir), "\n")
