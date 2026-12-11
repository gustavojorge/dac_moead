#include "./headers/main.h"
#include "./headers/globals.h"
#include "./headers/metaheuristics/moead/modules/controller.h"
#include "./headers/global_modules/genetic_operators/operators.h"

#include <iostream>
#include <string>
#include <ctime>
using namespace std;

int countRevalue = 0;

BoundedParetoSet * pareto = new BoundedParetoSet();
int stop_criteria = 1000000;
string algorithm = "moead";
string instance = "A";
string root_folder = "./";
string crossover_type = "onepoint";
string mutation_type = "random";
unsigned int seed = time(nullptr);
string controller_type = "fixed";

int main(int argc, char* argv[]){

    if(argc == 2){
        instance = argv[1];
    } else if (argc > 2){
        instance = argv[1];
        root_folder = argv[2];
    }

    if(argc > 5){
        crossover_type = argv[5];
    }

    if(argc > 6){
        mutation_type = argv[6];
    }

    if(argc > 7){
        try{
            seed = stoul(argv[7]);
        } catch(const exception &e){
            cerr << "ERROR: Invalid seed: " << argv[7] << " (use a non-negative integer)" << endl;
            return 1;
        }
    }

    if(argc > 8){
        controller_type = argv[8];
    }

    if(!controller_is_valid(controller_type)){
        cerr << "ERROR: Invalid controller: " << controller_type << " (use fixed, random, dqn or dual)" << endl;
        return 1;
    }

    if(crossover_index(crossover_type) < 0){
        cerr << "ERROR: Invalid crossover type: " << crossover_type << " (use onepoint, blockswap, blockcopy, uniform or windstrip)" << endl;
        return 1;
    }

    if(mutation_type != "random" && mutation_type != "worst" && mutation_type != "movement"){
        cerr << "ERROR: Invalid mutation type: " << mutation_type << " (use random, worst or movement)" << endl;
        return 1;
    }

    string path;

    int num_neighbors = 10;

    get_instance_info(argc, argv);

    int sum = 0;
    for(auto elem : turbines_per_zone)
        sum += elem;

    cout << endl;
    cout << "Number of subproblems: " << SIZE_OF_POPULATION << endl;
    cout << "Number of neighbors: " << num_neighbors << endl;
    cout << "Number of fixed turbines: " << fixd.size() << endl;
    cout << "Number of mobile turbines: " << sum << endl;
    cout << "Wind: " << wind << endl;
    cout << "Angle: " << angle << endl;
    cout << "Crossover: " << crossover_type << endl;
    cout << "Mutation: " << mutation_type << endl;
    cout << "Seed: " << seed << endl;
    cout << "Controller: " << controller_type << endl << endl;

    cout << "Run time:" << endl;
    
    auto population = create_initial_population(SIZE_OF_POPULATION);
    moead(population);
}