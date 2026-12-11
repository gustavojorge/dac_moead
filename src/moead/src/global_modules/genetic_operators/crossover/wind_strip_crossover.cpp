#include "../../../../headers/global_modules/generate_initial_population/population.h"
#include "../../../../headers/global_modules/genetic_operators/wind_strip_crossover.h"
#include "../../../../headers/global_modules/evaluation.h"
#include <cmath>
#include <cstdlib>
#include <vector>

using namespace std;

const int WIND_STRIP_MAX_ATTEMPTS = 10;
const double WIND_STRIP_MIN_FRACTION = 0.1;
const double WIND_STRIP_MAX_FRACTION = 0.5;

static double random_fraction(){
  return WIND_STRIP_MIN_FRACTION + (static_cast<double>(rand()) / RAND_MAX) * (WIND_STRIP_MAX_FRACTION - WIND_STRIP_MIN_FRACTION);
}

static void add_turbine(Solution &offspring_solution, Turbine turbine, int zone, int &id_new){
  turbine.id = id_new;
  offspring_solution.grid[zone][turbine.index] = id_new;
  offspring_solution.turbines[zone].push_back(turbine);
  id_new++;
}

static void wind_strip_zone(Solution &base_solution, Solution &donor_solution, Solution &offspring_solution, int zone, int &id_new){
  vector<Foundation> &zone_foundations = foundations[zone];
  offspring_solution.grid[zone].assign(zone_foundations.size(), 0);

  if(!donor_solution.turbines[zone].empty()){
    double radians = angle * M_PI / 180.0;
    double across_x = -sin(radians);
    double across_y = cos(radians);
    auto across = [&](double x, double y){
      return x * across_x + y * across_y;
    };

    double low = across(zone_foundations[0].x, zone_foundations[0].y);
    double high = low;
    for(const Foundation &f : zone_foundations){
      low = min(low, across(f.x, f.y));
      high = max(high, across(f.x, f.y));
    }

    for(int attempt = 0; attempt < WIND_STRIP_MAX_ATTEMPTS; attempt++){
      Turbine &center = donor_solution.turbines[zone][rand() % donor_solution.turbines[zone].size()];
      double middle = across(center.x, center.y);
      double half_width = (high - low) * random_fraction() / 2.0;

      auto inside_strip = [&](const Turbine &t){
        return fabs(across(t.x, t.y) - middle) <= half_width;
      };

      vector<Turbine> outside_base;
      int inside_base = 0;
      for(const Turbine &t : base_solution.turbines[zone]){
        if(inside_strip(t)){
          inside_base++;
        } else {
          outside_base.push_back(t);
        }
      }

      vector<Turbine> inside_donor;
      for(const Turbine &t : donor_solution.turbines[zone]){
        if(inside_strip(t)){
          inside_donor.push_back(t);
        }
      }

      if((int) inside_donor.size() < inside_base){
        continue;
      }

      int excess = inside_donor.size() - inside_base;
      for(int i = 0; i < excess; i++){
        outside_base.erase(outside_base.begin() + rand() % outside_base.size());
      }

      for(const Turbine &t : outside_base){
        add_turbine(offspring_solution, t, zone, id_new);
      }
      for(const Turbine &t : inside_donor){
        add_turbine(offspring_solution, t, zone, id_new);
      }
      return;
    }
  }

  for(const Turbine &t : base_solution.turbines[zone]){
    add_turbine(offspring_solution, t, zone, id_new);
  }
}

static bool same_layout(Solution &a, Solution &b){
  for(int z = 0; z < num_zones; z++){
    for(int p = 0; p < (int) a.grid[z].size(); p++){
      if((a.grid[z][p] != 0) != (b.grid[z][p] != 0)){
        return false;
      }
    }
  }
  return true;
}

Solution wind_strip_crossover(Solution &base_solution, Solution &donor_solution){

  Solution offspring_solution;
  offspring_solution.grid.resize(num_zones);
  offspring_solution.turbines.resize(num_zones);

  int id_new = fixd.size();

  for(int z = 0; z < num_zones; z++){
    wind_strip_zone(base_solution, donor_solution, offspring_solution, z, id_new);
  }

  if(same_layout(offspring_solution, base_solution)){
    return base_solution;
  }

  if(same_layout(offspring_solution, donor_solution)){
    return donor_solution;
  }

  evaluate_and_register(offspring_solution);

  return offspring_solution;
}
