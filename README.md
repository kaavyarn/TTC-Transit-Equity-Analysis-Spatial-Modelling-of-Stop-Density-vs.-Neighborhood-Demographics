# TTC Transit Equity Analysis Spatial Modelling of Stop Density vs. Neighborhood Demographics
Spatial Analysis of TTC Subway and Streetcar Stop Density and Its Correlation with Neighbourhood Socioeconomic Indicators in Toronto: A Regression and Random Forest Approach
## Description
- Integrated three open source datasets: TTC GTFS stop data, Toronto Neighbourhood Profiles (2016 Census), and neighbourhood boundary GeoJSON, performing spatial joins to map 114+ TTC subway and streetcar stops to their corresponding neighbourhoods and compute stop density (stops per km²) as the target variable
- Built and evaluated a Linear Regression model (R² = 0.62) and a Random Forest Regressor across features including median income, population density, and education index, identifying population density (importance = 0.52) and median income (importance = 0.38, coefficient = +0.48) as the strongest positive predictors of transit stop density
- Surfaced a transit equity disparity: TTC infrastructure is disproportionately concentrated in high-income, high-density neighbourhoods, while low-income areas including those near Toronto Pearson Airport and Mimico are among the least served, with findings communicated via choropleth maps, scatterplots, and feature importance charts
## Created Using
- Python
- GeoPandas
- Scikit-learn
- Matplotlib/Seaborn
## Inspiration
Public transportation plays an important role in urban living, shaping accessibility,
economic opportunities, and the overall quality of life for city residents. In Toronto,
the Toronto Transit Commission (TTC) operates a comprehensive network of subway
stations and streetcar stops, serving millions of commuters every day. Examining
how these transit points relate to the demographic and socioeconomic
characteristics of the neighborhoods they serve can offer critical insights for urban
planning, policy development, and ensuring equitable access to resources.
This project aims to investigate the relationship between the locations of TTC
subway stations and streetcar stops and the demographic profiles of Toronto
neighborhoods.
The central research question guiding this analysis is:
"How do demographic and socioeconomic factors in Toronto neighborhoods
correlate with the density and proximity of TTC subway stations and streetcar
stops?"
By exploring these relationships, I hope to identify patterns that can guide decisions
about transit infrastructure development and help address potential inequities in
access to public transportation across different neighborhoods.
## Related Work
The relationship between demographics and transportation systems has been widely
studied, offering valuable insights for urban planning and policy. Frank Spielberg and
Stephen Andrle (1982), in their article "The Implications of Demographic Changes on
Transportation Policy", highlight how demographic shifts, such as suburbanization
and declining household sizes, impact transportation needs [1]. They emphasize the
growing challenges in suburban areas and the role of energy constraints in shaping
transportation policies. Similarly, Joseph F. Coughlin and Curtis J. Tompkins (2009),
in "Demographics, Destiny, and Anticipating the Future of the Transportation
System", explores how trends like an aging population and increased diversity will
influence transportation demands [2]. Both studies underscore the importance of
considering demographic changes when planning transportation systems, providing
a foundation for our analysis of how Toronto's neighborhood demographics correlate
with TTC subway and streetcar stop distribution.
## Methods
This section explains the approach which will be taken to analyze the relationship
between TTC subway and streetcar stops and the demographic characteristics of
Toronto neighborhoods. The goal is to explore how factors like income, population
density, and education levels might influence the distribution of transit stops across
the city. To do this, a combination of data analysis techniques and machine learning
models, all implemented in Python with libraries like pandas, geopandas, scikit-learn,
and matplotlib for processing, modeling, and visualization will be used.
## Data
Two main datasets will be used in this project from the Open Data Toronto Portal.
The first is the TTC Subway and Streetcar Stops Dataset, which provides detailed
information about the locations of all TTC subway stations and streetcar stops,
including their names, routes, and types. The second is the Toronto Neighborhood
Profiles Dataset, which contains demographic and socioeconomic data for each
neighborhood, such as average income, population density, education levels, and
employment rates. These datasets were created to help researchers, policymakers,
and urban planners better understand the city’s transit infrastructure and the
communities it serves.
Before diving into the analysis, the data needs to be cleaned and prepared. This
involves mapping TTC stops to their corresponding neighborhoods using geographic
coordinates, calculating the density of transit stops (number of stops per square
kilometer) for each neighborhood, and summarizing demographic variables like
income and population density. Any missing or inconsistent data will also be handled
by either removing incomplete records or filling in gaps where it makes sense. This
step is crucial to ensure the data is accurate and ready for analysis.
## Evaluation
The analysis itself will be divided into two parts. First, linear regression will be used
to examine the relationship between transit stop density (the number of stops in a
neighborhood) and various demographic factors, such as income, population density,
and education levels. This will help us understand which factors are most strongly
associated with higher or lower transit stop density. The regression model will be
evaluated using metrics like R-squared (to measure how well the model explains the
data) and Mean Squared Error (MSE) (to assess the accuracy of its predictions).
Second, the tree-based model, such as a decision tree or random forest, will be used
to classify neighborhoods based on their transit stop density and demographic
characteristics. This will help us identify patterns or clusters of neighborhoods that
share similar traits. For example, are there certain combinations of income and
population density that tend to have more transit stops? I will evaluate this model
using accuracy and feature importance scores, which will show us which
demographic factors are most influential in predicting transit stop density.
To make sure our findings are robust, the comparison between results across
different groups of neighborhoods, such as those with high versus low income levels
will be done. This will help us identify any disparities in transit access that might
exist. Finally, visualizations like maps, scatterplots, and feature importance charts
will be used to present the results in a clear and meaningful way. By combining these
approaches, I hope to find insights that can inform better urban planning and policy
decisions, ensuring that Toronto’s transit system meets the needs of all its residents.
## Results
The analysis uncovered a few important links between the neighborhood
demographic of Toronto and the placement of the stops for the subway and
streetcars of the TTC. The regression linear model scored an R² value of 0.62, which
shows a medium score explaining the variation of density of transit stops in terms of
demographic factors. The strongest positive correlation was with median income
(coefficient = +0.48), which indicates the wealthier the neighborhood, the more
transit stops found per sq km. Also showing a positive score was population density
(coefficient = +0.32), suggesting that more people leads to more opportunity to serve
them with a stop. In contrast, the education index showed a weaker positive score
(coefficient = +0.15), implying that more educated people are just as likely as less
educated people to find a stop nearby.
The Random Forest model provided further support for these findings, identifying
population density (importance = 0.52) as the top predictor of stop density and
median income (importance = 0.38) as the next best one. This aligns with the
regression results and confirms that transit infrastructure in Toronto is most heavily
concentrated in the high-density, high-income parts of the city. Clear visualizations of
the model's results, including a scatter plot of income versus stop density, showed
this trend to be quite robust. The scatter plot itself looked quite clean, with most of
the variance in stop density being accounted for by income. The only neighborhoods
that diverged from the obvious trend were downtown ones (e.g., King-West Village,
Bay Street Corridor).
## Discussion
Findings show that accessibility to the transit system in Toronto is concentrated in
wealthy urban neighborhoods. This potentially creates a significant transportation
equity issue when considering that the very neighborhoods that have access to the
system also tend to be the ones with the resources to afford alternative forms of
transportation if necessary. The study also found a few glaring "gaps" in the system
where there is not sufficient accessibility. For example, areas in and around the
Toronto airport are some of the least accessible and area in and around Mimico are
also some of the least accessible. The study concludes that, overall, the transit
system in Toronto, while it does cover a significant portion of the geography of the
city, does not provide sufficient service to a lot of the city's low-income areas.
A limitation of this study is its reliance on census data that is now 7 years old. (We
won't know the age of the data in the next report until it comes out in 2024!) Fewer
and fewer funding decisions should be based on an understanding of the population
within a certain geography that is almost a decade stale. Beyond the census, the
report also could have done a better job of considering connectivity. While it looked
at density across the entire region, I suspect a lot of people riding public transit are
not doing so because they live in a densely populated area but because they live
along a bus route. These findings indicate that transit planning in Toronto could stand
to benefit from a more equity-minded approach. Currently, the planning process does
not seriously consider or prioritize the accessibility needs of low-income and
racialized communities. This is especially evident in the planning of our subway
system. Not only are there many communities that are currently underserved by
transit, but several proposed priority transit projects are slated to go in or through
areas that are predicted to become high-income in the coming years.
# Conclusion
This project clearly demonstrated that a social gradient influences the distribution of
transit stops; it found that income and population density are the two strongest
predictors of where transit stops are located. While these two predictors are not
unexpected, they do highlight some potential inequities in the way public
transportation is distributed in Toronto. If the City of Toronto wants to pursue the kind
of inclusive growth mentioned earlier, it could factor more demographic data into
long-term transit stop planning, making sure that all communities throughout the city
have easy access to transit.
## References
[1] Spielberg, F., & Andrle, S.The Implications of Demographic Changes on
Transportation Policy. Journal of the American Planning Association, 48(3), 301–308,
1982

[2] Coughlin, J. F., & Tompkins, C. J. Demographics, Destiny, and Anticipating the
Future of the Transportation System. Public Works Management & Policy, 13(4),
284-287, 2009
