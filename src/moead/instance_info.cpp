#include <iomanip>
#include "./headers/global_modules/generate_initial_population/generate_rSolution.h"
#include "./headers/instance_info.h"
#include <fstream>
#include <iostream>
#include <string>
#include <time.h>
#include <random>
#include <chrono>
#include <map>
#include <vector>
#include <cmath>
#include <stdexcept>
using namespace std;

vector<vector<Foundation>> foundations(3);
vector<Turbine> fixd;
extern string folder_name_adaptative_walk;
extern unsigned int seed;
extern string folder_name_random_walk;

int num_zones;
int id = 0;
float wind = 10.0;
float power, powerFxd;
float thrust_coef = 1.0;
float tcFxd = 1.0;
float angle = 30.0;

map<string, vector<int>> turbines_instace = {
    {"A", {26, 8}},
    {"B", {99}},
    {"C", {60, 30}},
    {"D", {170}},
    {"E", {7, 94, 36}},
    {"F", {132, 26}},
    {"G", {140}},
    {"H", {158, 30}},
    {"I", {313}},
    {"J", {136, 74, 25}}
};

vector<int> turbines_per_zone;

extern int walk_length;
extern float percent_neighbors;

const float CURVE_SPEED_TOLERANCE = 1e-3;

// Reads a turbine curve (wind speed, power, thrust coefficient) and returns the values at wind_speed:
// the row with the same speed (within CURVE_SPEED_TOLERANCE), the linear interpolation between the two
// surrounding rows, or the first or last row when wind_speed is outside the table
static void read_turbine_curve(const string &path, float wind_speed, float &curve_power, float &curve_thrust){
    ifstream curve(path);

    if(curve.fail()){
        cout << "ERROR: '/instances/wtg' not found" << endl;
        throw invalid_argument("'/instances/wtg' not found");
    }

    vector<float> speeds, powers, thrusts;
    float s, p, c;
    while(curve >> s >> p >> c){
        speeds.push_back(s);
        powers.push_back(p);
        thrusts.push_back(c);
    }

    if(wind_speed <= speeds.front() + CURVE_SPEED_TOLERANCE){
        curve_power = powers.front();
        curve_thrust = thrusts.front();
        return;
    }

    for(int k = 0; k + 1 < (int) speeds.size(); k++){
        if(fabs(speeds[k + 1] - wind_speed) <= CURVE_SPEED_TOLERANCE){
            curve_power = powers[k + 1];
            curve_thrust = thrusts[k + 1];
            return;
        }
        if(speeds[k + 1] > wind_speed){
            float w = (wind_speed - speeds[k]) / (speeds[k + 1] - speeds[k]);
            curve_power = powers[k] + w * (powers[k + 1] - powers[k]);
            curve_thrust = thrusts[k] + w * (thrusts[k + 1] - thrusts[k]);
            return;
        }
    }

    curve_power = powers.back();
    curve_thrust = thrusts.back();
}

void get_instance_info(int argc, char* argv[]){
    cout << fixed << setprecision(12);

    default_random_engine re{seed};
    uniform_real_distribution<double> dist(0.0, 1.0);

    srand(seed);
    
    string instance = "A";
    string pathFolders = "..";
    string windFile = "RVO_HKN.txt";

    ifstream file;
    Foundation t;
    Turbine turb;

    string _, strX, strY, strCost;
    string zone;



    if(argc > 1 && argc < 5){
        instance = (string) argv[1];
    } else if(argc >= 5){
        instance = (string) argv[1];
        angle = stof((string) argv[3]);
        wind = stof((string) argv[4]);
    }
    //     instance = (string) argv[1];
    //     walk_length = atoi(argv[2]);
    // } else if(argc == 4){
    //     instance = (string) argv[1];
    //     walk_length = atoi(argv[2]);
    //     percent_neighbors = stof(argv[3]);

    //     folder_name_random_walk =  "l" + string(argv[2]) + "_r" + string(argv[3]);
    //     folder_name_adaptative_walk = "l" + string(argv[2]);   
    // } else if(argc == 5){
    //     instance = (string) argv[1];
    //     walk_length = atoi(argv[2]);
    //     percent_neighbors = stof(argv[3]);
    //     pathFolders = (string) argv[4];
    // } else if(argc > 6){
    //     instance = (string) argv[1];
    //     walk_length = atoi(argv[2]);
    //     percent_neighbors = stof(argv[3]);
    //     pathFolders = (string) argv[4];
    //     windFile = (string) argv[5];
    // };

    // file.open(pathFolders + "/instances/wind/" + windFile);

    // if(file.fail()){
    //     cout << "ERROR: Invalid wind file" << endl;
    //     throw invalid_argument("Invalid wind file");
    // }

    // double rand_double = dist(re);
    // double accChance = 0.0;
    // double aux;

    // while(file.good()){
    //     file >> angle >> wind >> aux;
    //     if(accChance + aux > rand_double){
    //         break;
    //     }
    //     accChance += aux;
    // }

    // file.close();

    file.open(pathFolders + "/instances/site/" + instance + "/availablePositions.txt");

    if(file.fail()){
        cout << "ERROR: Invalid instance" << endl;
        throw invalid_argument("Invalid instance");
    }

    while(file.good() ){
        file >> strX >> strY >> _ >> strCost >> zone;
        t.x = stold(strX);
        t.y = stold(strY);
        t.cost = stold(strCost);

        foundations[stoi(zone) - 1].push_back(t);
    }

    num_zones = stoi(zone);

    file.close();

    foundations[num_zones - 1].pop_back();

    if(turbines_instace.count(instance) > 0){
        turbines_per_zone = turbines_instace[instance];
    } else {
        file.open(pathFolders + "/instances/site/" + instance + "/turbines_per_zone.txt");

        if(file.fail()){
            cout << "ERROR: Invalid instance name" << endl;
            throw invalid_argument("Invalid instance folder name");
        }

        turbines_per_zone.resize(num_zones);

        for(int i = 0; i < num_zones; i++){
            file >> turbines_per_zone[i];
            // cout << turbines_per_zone[i] << " " << turbines_per_zone.size() << endl;
        }

        file.close();
    }

    read_turbine_curve(pathFolders + "/instances/wtg/" + "NREL-10-179.txt", wind, powerFxd, tcFxd);
    read_turbine_curve(pathFolders + "/instances/wtg/" + "NREL-15-240.txt", wind, power, thrust_coef);

    file.open(pathFolders + "/instances/site/" + instance + "/fixed_wf.txt");

    turb.diameter = 179;
    turb.power = powerFxd;
    turb.thrust_coef = tcFxd;
    turb.height = 119;

    while(file.good()){
        file >> strX >> strY >> _ >> strCost >> zone;
        turb.id = id;
        turb.x = stof(strX);
        turb.y = stof(strY);

        fixd.push_back(turb);
        id++;
    }

    fixd.pop_back();

    file.close();
}